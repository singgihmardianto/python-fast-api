import calendar
from decimal import Decimal
from datetime import datetime, date
from typing import TypeVar
from sqlalchemy.sql import text
from sqlalchemy.exc import IntegrityError
from dev_ssoephom.abstract.EventBus import EventBus
from dev_ssoephom.util.Exception import sqlError, invalidRequest
from dev_ssoephom.util.Method import coalesce
from dev_ssoephom.abstract.AbstractService import AbstractService

T = TypeVar("T")  # For scheme
U = TypeVar("U")  # For entity
V = TypeVar("V")  # For detail entity


class GeneralAbstract(AbstractService):
    def getChildEntity():
        """
        :returns: sqlalchemy entity
        :raise NameError
        """
        raise NameError("Missing implementation of getChildEntity in subclass.")
        pass

    def getProtectedChildFields():
        """
        :returns: list of columns name that are not allowed to be updated
        :raise NameError
        """
        raise NameError(
            "Missing implementation of getProtectedChildFields in subclass."
        )
        pass

    def prefillDetailEntity():
        """
        :raise NameError
        """
        raise NameError("Missing implementation of preProcessDetail in subclass.")
        pass

    def fillEntity(cls, entity: U):
        """
        :raise NameError
        """
        raise NameError("Missing implementation of fillEntity in subclass.")
        pass

    def fillDetailEntity(cls, detail: V, entity: U, db):
        """
        :raise NameError
        """
        raise NameError("Missing implementation of fillDetailEntity in subclass.")
        pass

    @classmethod
    def createQueryBuilder(cls):
        """

        :returns: SQLAlchemy default query
        """
        return cls.db.query(cls.getEntity()).where(
            cls.getEntity().delete_at == None  # noqa: E711
        )  # noqa: E711

    @classmethod
    def getDocumentNumberFormat(cls, entityName=None):
        # TODO: Read format from setting
        documentType = (
            entityName
            if entityName is not None
            else cls.__name__.removesuffix("Service").lower()
        )
        if documentType == "purchase":
            return "PURCHASE/%Y%/%M%/%NO%"
        elif documentType == "purchase_receive_no":
            return "RECEIVE_NO/%Y%/%M%/%NO%"
        elif documentType == "debitmemo":
            return "DM/%Y%/%M%/%NO%"
        elif documentType == "dm_delivery_no":
            return "DM_DELIVERY_NO/%Y%/%M%/%NO%"
        return "%NO%"

    @classmethod
    def getLastDocumentNumber(cls, documentDate=datetime.now(), entityName=None):
        startDate = date(documentDate.year, documentDate.month, 1)
        endDay = calendar.monthrange(documentDate.year, documentDate.month)[1]
        endDate = date(documentDate.year, documentDate.month, endDay)
        lastEntry = (
            cls.createQueryBuilder()
            .filter(cls.getEntity().document_date.between(startDate, endDate))
            .order_by(text("create_at DESC"))
            .first()
        )
        if lastEntry is None:
            return 0

        format = cls.getDocumentNumberFormat(entityName).split("/")
        index = format.index("%NO%") if "%NO%" in format else -1
        return int(lastEntry.document_no.split("/")[index])

    @classmethod
    def getDocumentNumber(cls, documentDate=datetime.now, entityName=None) -> str:
        lastNumber = cls.getLastDocumentNumber(documentDate, entityName=entityName)
        lastNumber += 1
        format = cls.getDocumentNumberFormat(entityName=entityName)
        return (
            format.replace("%Y%", documentDate.strftime("%Y"))
            .replace("%M%", documentDate.strftime("%m"))
            .replace("%NO%", str(lastNumber).zfill(3))
        )

    @classmethod
    def summarize(cls, entity: U):
        """
        Calculate and summary a transaction:
        - entity.subtotal = (price - discount) * qty
        - entity.tax = entity.subtotal * tax ratio
        - entity.grand_total - entity.subtotal + entity.tax
        - entity.round_total = entity.grand_total - sum of detail grand_total
        """

        # TODO: Tax ratio should be in setting instead of hard coded
        taxInfo = ""
        if hasattr(entity, "supplier_id"):
            # Purchase
            _q = cls.db.execute(
                text("SELECT tax_info FROM contact WHERE id = :id"),
                {"id": entity.supplier_id},
            )
            taxInfo = _q.fetchone()[0]
        else:
            # Sale
            _q = cls.db.execute(
                text("SELECT tax_info FROM contact WHERE id = :id"),
                {"id": entity.customer_id},
            )
            taxInfo = _q.fetchone()[0]

        return entity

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
            newEntity = cls.prefillDetailEntity(
                data.detail, newEntity
            )  # Preprocess detail
            newEntity = cls.fillDetailEntity(
                newEntity.detail, newEntity, cls.db
            )  # Fill detail
            cls.db.add(newEntity)
            newEntity = cls.summarize(newEntity)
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
            if id is not None and id != 0:
                theEntity = cls.get(id)
                updateAt = datetime.now()
                # Prefill entity
                for key, value in data.model_dump().items():
                    if key not in ["detail"] + cls.getProtectedFields():
                        setattr(theEntity, key, value)
                if hasattr(theEntity, "update_at"):
                    theEntity.update_at = updateAt
                theEntity = cls.fillEntity(theEntity)
                # delete detail
                for detail in [
                    findDetail
                    for findDetail in theEntity.detail
                    if findDetail.id in data.delete_detail
                ]:
                    detail.delete_at = updateAt
                # Prefill detail entity
                # Process edit detail entity
                for detail in theEntity.detail:
                    # updatedDetail = [
                    #     _detail for _detail in data.detail if _detail.id == detail.id
                    # ]
                    # updatingDetail = False
                    # for key, value in updatedDetail.model_dump().items():
                    #     if key not in cls.getProtectedChildFields() and value != getattr(
                    #         detail, key
                    #     ):
                    #         setattr(detail, key, value)
                    #         updatedDetail = True
                    # if updatingDetail:
                    #     detail.update_at = updateAt

                    updatedDetail = next(
                        (_detail for _detail in data.detail if _detail.id == detail.id),
                        None,
                    )
                    updatingDetail = False
                    if updatedDetail:
                        for key, value in updatedDetail.model_dump().items():
                            if (
                                key not in cls.getProtectedChildFields()
                                and value != getattr(detail, key)
                            ):
                                setattr(detail, key, value)
                                updatingDetail = True
                        if updatingDetail:
                            detail.update_at = updateAt
                # create new detail first
                for _detail in cls.prefillDetailEntity(data.new_detail):
                    cls.db.add(_detail)
                    theEntity.detail.append(_detail)
                theEntity = cls.fillDetailEntity(theEntity.detail, theEntity, cls.db)
                theEntity = cls.summarize(theEntity)
                cls.db.commit()
                cls.db.refresh(theEntity)
                return cls.toOutput(theEntity)
        except IntegrityError as ie:
            return sqlError(f"{ie.orig.pgcode}, {ie.orig.pgerror}")
        finally:
            cls.db.rollback()
