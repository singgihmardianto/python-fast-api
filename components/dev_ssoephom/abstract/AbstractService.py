import math
from abc import ABC
from datetime import datetime
from typing import TypeVar
from sqlalchemy.orm import Session
from sqlalchemy.sql import text
from sqlalchemy.exc import IntegrityError
from dev_ssoephom.abstract.EventBus import EventBus
from dev_ssoephom.util.Exception import sqlError, invalidRequest

T = TypeVar("T")  # For scheme
U = TypeVar("U")  # For entity
V = TypeVar("V")  # For detail entity


class AbstractService(ABC):

    @classmethod
    def __init__(self, db: Session):
        self.db: Session = db

    def getEntity():
        """
        :returns: sqlalchemy entity
        :raise NameError
        """
        raise NameError("Missing implementation of getEntity in subclass.")
        pass

    def getProtectedFields():
        """
        :returns: list of columns name that are not allowed to be updated
        :raise NameError
        """
        raise NameError("Missing implementation of getProtectedFields in subclass.")
        pass

    def getFilteredFields():
        """
        :returns: list of columns name that allowed to be filtered
        :raise NameError
        """
        raise NameError("Missing implementation of getFilteredFields in subclass.")
        pass

    @classmethod
    def customQueryFilter():
        """
        :raise NameError
        """
        raise NameError("Missing implementation of getFilteredFields in subclass.")
        pass

    @classmethod
    def prefillEntity(cls, input: T):
        raise NameError("Missing implementation of prefillEntity in subclass.")
        pass

    @classmethod
    def fillEntity(cls, entity: U):
        raise NameError("Missing implementation of fillEntity in subclass.")
        pass

    @classmethod
    def toOutput(data: U):
        raise NameError("Missing implementation of toOutput in subclass.")
        pass

    @classmethod
    def toListOutput(self, data: U, page: int, perPage: int, total: int):
        return {
            "page": page,
            "total": total,
            "totalPage": (
                math.ceil(total / perPage) if math.floor(total / perPage) > 0 else 1
            ),
            "perPage": perPage,
            "data": data,
        }

    @classmethod
    def createQueryBuilder(cls):
        """

        :returns: SQLAlchemy default query
        """
        return cls.db.query(cls.getEntity()).where(
            cls.getEntity().delete_at == None  # noqa: E711
        )  # noqa: E711

    @classmethod
    def get(cls, id: int):
        entity = cls.getEntity()
        """
        Some entity use id; some use 'key'
        """
        if hasattr(entity, "id"):
            return (
                cls.db.query(entity)
                .where(entity.id == id)
                .where(
                    entity.delete_at == None,  # noqa: E711
                )
                .first()
            )
        else:
            return (
                cls.db.query(entity)
                .where(entity.key == id)
                .where(
                    entity.delete_at == None,  # noqa: E711
                )
                .first()
            )

    @classmethod
    def index(
        cls,
        order: str,
        orderBy: str,
        q: list,
        filteredColumn: list,
        page: int = 0,
        perPage: int = 100,
    ):
        """
        Process get all data

        :params order: String "ASC" / "DESC"
        :params orderBy: Column's name
        :params q: list of string, what to search in a column
        :params filteredColumn: list of column's name, relation between columns is AND
        :params page:


        Filtered the data
        - Make sure column's in filteredColumn is filterable
        - Custom query filter

        Order the data
        - orderBy is the column name
        - order is the order method "ASC" / "DESC"
        """
        mainQuery = cls.createQueryBuilder()
        filteredColumn = [
            column for column in filteredColumn if column in cls.getFilteredFields()
        ]
        if hasattr(cls, "customQueryFilter"):
            mainQuery = cls.customQueryFilter(
                query=mainQuery, filteredColumn=filteredColumn, q=q
            )
        else:
            for index, column in enumerate(filteredColumn):
                theColumn = getattr(cls.getEntity, column, "")
                mainQuery = mainQuery.where(theColumn.like(f"%{q[index]}%"))
        if orderBy in cls.getEntity().__dict__.keys():
            mainQuery = mainQuery.order_by(text(f"{orderBy} {order}"))

        if perPage == -1:
            items = mainQuery._clone().all()
        else:
            items = mainQuery._clone().offset((page - 1) * perPage).limit(perPage).all()

        total = mainQuery.count()
        return cls.toListOutput(items, page=page, perPage=perPage, total=total)

    @classmethod
    def create(cls, data: T):
        """

        :params data: user input's data
        :returns output data

        - Prefill entity will create new DB entity fill with user's input
        - Fill entity validate input and override it's input

        :events
        - Triggered event created_%%class_name%%
        """
        try:
            newEntity = cls.prefillEntity(data)
            newEntity = cls.fillEntity(newEntity)
            cls.db.add(newEntity)
            EventBus.triggerOnCreate(cls, db=cls.db, newData=newEntity)
            cls.db.commit()
            return cls.toOutput(newEntity)
        except IntegrityError as ie:
            return sqlError(f"{ie.orig.pgcode}, {ie.orig.pgerror}")
        finally:
            cls.db.rollback()

    @classmethod
    def update(cls, id: int, data: T):
        """

        :params id:
        :params data: user input's data
        :returns updated data

        - Get current data
        - Prefill entity with user's input
          - Makesure protectedFields is not mutated by user
        - Fill entity validate input and override it's input
        """
        try:
            theEntity = cls.get(id)
            for key, value in data.model_dump().items():
                if key not in cls.getProtectedFields():
                    setattr(theEntity, key, value)
            theEntity = cls.fillEntity(theEntity)
            if hasattr(theEntity, "update_at"):
                theEntity.update_at = datetime.now()
            cls.db.commit()
            cls.db.refresh(theEntity)
            return cls.toOutput(theEntity)
        except IntegrityError as ie:
            return sqlError(f"{ie.orig.pgcode}, {ie.orig.pgerror}")
        finally:
            cls.db.rollback()

    @classmethod
    def delete(cls, id: int):
        """

        :params id
        :returns boolean True or False

        - Get current data
        - Delete data
        """
        try:
            theEntity = cls.get(id)
            if theEntity:
                theEntity.delete_at = datetime.now()
                cls.db.commit()
                return cls.toOutput(theEntity.delete_at is not None)
            return invalidRequest("Data not found or has been deleted")
        except IntegrityError as ie:
            return sqlError(f"{ie.orig.pgcode}, {ie.orig.pgerror}")
        finally:
            cls.db.rollback()

    @classmethod
    def on(cls, eventName, func):
        EventBus.on(eventName=eventName, callback=func)
