from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from dev_ssoephom.coa.entity import Account_Type, Generic_Visibility


class CoaNode(BaseModel):
    key: str
    name: Optional[str] = None
    description: Optional[str] = None
    account_type: Account_Type
    visibility: Generic_Visibility = Generic_Visibility.VISIBLE


class Coa(CoaNode):
    parent_id: Optional[int] = None

    class Config:
        from_attributes: True


class UpdateCoa(BaseModel):
    parent_id: Optional[int] = None
    key: Optional[str] = None
    name: Optional[str] = None
    description: Optional[str] = None
    account_type: Optional[Account_Type] = None
    visibility: Optional[Generic_Visibility] = None

    class Config:
        from_attributes = True


class CoaOutput(BaseModel):
    id: int
    parent: Optional[CoaNode] = None
    key: str
    name: Optional[str] = None
    description: Optional[str] = None
    account_type: Account_Type

    create_at: datetime
    update_at: datetime


class BaseResponse(BaseModel):
    data: Optional[CoaOutput]


class BaseListResponse(BaseModel):
    page: int
    perPage: int
    total: int
    totalPage: int
    data: Optional[List[CoaOutput]] = None
