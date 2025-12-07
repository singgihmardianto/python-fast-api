from dev_ssoephom.coa import entity, schema
from dev_ssoephom.abstract.AbstractService import AbstractService


class CoaService(AbstractService):
    def getEntity():
        """
        :returns: sqlalchemy entity
        :raise NameError
        """
        return entity.Coa

    def getProtectedFields():
        """
        :returns: list of columns name that are not allowed to be updated
        :raise NameError
        """
        return ["id"]

    def getFilteredFields():
        """
        :returns: list of columns name that allowed to be filtered
        :raise NameError
        """
        return [
            "key",
            "name",
            "description",
            "account_type",
        ]

    def prefillEntity(input: schema.Coa):
        """
        Create new entity, prefilled with input data
        """
        return entity.Coa(**input.model_dump())

    def fillEntity(entity: entity.Coa):
        """
        Mutate entity here, override fields from user input to validate it's input
        """
        return entity

    def toOutput(data):
        return {"data": data}

    def customQueryFilter(query, q, filteredColumn):
        for index, column in enumerate(filteredColumn):
            theColumn = getattr(entity.Coa, column, None)

            if column == "account_type":
                enumValue = next(
                    (
                        type
                        for i, type in enumerate(entity.Account_Type)
                        if type.value == q[index]
                    )
                )
                query = query.where(theColumn.in_([enumValue]))
            else:
                query = query.where(theColumn.ilike(f"%{q[index]}%"))
        return query
