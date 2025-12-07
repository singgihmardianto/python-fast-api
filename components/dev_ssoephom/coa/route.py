from fastapi import APIRouter, Request
from dev_ssoephom.coa.schema import (
    Coa,
    UpdateCoa,
    BaseListResponse,
    BaseResponse,
)
from dev_ssoephom.coa.service import CoaService
from enum import Enum


router = APIRouter(prefix="/coa", tags=["coa"])


class OrderEnum(Enum):
    ASC = "ASC"
    DESC = "DESC"


@router.get("/", response_model=BaseListResponse)
async def index(
    request: Request,
    q: str | None = None,
    filteredColumn: str | None = None,
    order: OrderEnum = OrderEnum.ASC,
    orderBy: str = None,
    page: int = 1,
    perPage: int = 10,
):
    return CoaService(db=request.state.config.get("db")).index(
        q=q.split(",") if q is not None else [],
        filteredColumn=filteredColumn.split(",") if filteredColumn is not None else [],
        page=page,
        perPage=perPage,
        order=order.value,
        orderBy=orderBy,
    )


@router.get("/{id}", response_model=BaseResponse)
async def get(request: Request, id: int = 0):
    return CoaService.toOutput(CoaService(db=request.state.config.get("db")).get(id=id))


@router.post("/", response_model=BaseResponse)
async def create(request: Request, contact: Coa):
    return CoaService(db=request.state.config.get("db")).create(data=contact)


@router.put("/{id}", response_model=BaseResponse)
async def update(request: Request, id: int, contact: UpdateCoa):
    return CoaService(db=request.state.config.get("db")).update(id=id, data=contact)


@router.delete("/{id}")
async def delete(request: Request, id: int):
    return CoaService(db=request.state.config.get("db")).delete(id)
