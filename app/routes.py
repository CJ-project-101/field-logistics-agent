from datetime import date
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from .database import get_session
from .models import Equipment, Shipment, WorkOrder
from .odata import build_query, field_names, to_dict


def entity_set(model, path):
    router = APIRouter(prefix=path, tags=[model.__name__])

    @router.get('')
    async def list_entities(
        filter_: str | None = Query(None, alias='$filter'),
        select: str | None = Query(None, alias='$select'),
        orderby: str | None = Query(None, alias='$orderby'),
        top: int = Query(50, alias='$top', ge=1, le=200),
        skip: int = Query(0, alias='$skip', ge=0),
        session: AsyncSession = Depends(get_session),
    ):
        fields = None
        if select:
            fields = {f.strip() for f in select.split(',')}
            unknown = fields - field_names(model)
            if unknown:
                raise HTTPException(400, f'Unknown field(s): {sorted(unknown)}')
        stmt = build_query(model, filter_, orderby, top, skip)
        rows = (await session.scalars(stmt)).all()
        return {'value': [to_dict(r, fields) for r in rows]}

    return router


equipment_router = entity_set(Equipment, '/odata/Equipment')
shipments_router = entity_set(Shipment, '/odata/Shipments')
work_orders_router = entity_set(WorkOrder, '/odata/WorkOrders')


class WorkOrderIn(BaseModel):
    equipment_id: int
    description: str = Field(min_length=5)
    priority: Literal['low', 'medium', 'high'] = 'medium'


@work_orders_router.post('', status_code=201)
async def create_work_order(body: WorkOrderIn, session: AsyncSession = Depends(get_session)):
    if await session.get(Equipment, body.equipment_id) is None:
        raise HTTPException(404, f'Equipment {body.equipment_id} not found')
    order = WorkOrder(**body.model_dump(), status='open', created_on=date.today())
    session.add(order)
    await session.commit()
    return to_dict(order)