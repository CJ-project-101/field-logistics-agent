from datetime import date

from fastapi import HTTPException
from sqlalchemy import select

OPS = {'eq': '__eq__', 'ne': '__ne__', 'gt': '__gt__', 'ge': '__ge__', 'lt': '__lt__', 'le': '__le__'}


def field_names(model):
    return {c.name for c in model.__table__.columns}


def coerce(column, raw):
    raw = raw.strip("'")
    pytype = column.type.python_type
    try:
        if pytype is date:
            return date.fromisoformat(raw)
        if pytype is int:
            return int(raw)
    except ValueError:
        raise HTTPException(400, f'Bad value {raw!r} for {column.name}')
    return raw


def build_query(model, filter_, orderby, top, skip):
    names = field_names(model)
    stmt = select(model)
    if filter_:
        for clause in filter_.split(' and '):
            parts = clause.strip().split(None, 2)
            if len(parts) != 3 or parts[1] not in OPS:
                raise HTTPException(400, f'Cannot parse filter clause: {clause!r}')
            field, op, raw = parts
            if field not in names:
                raise HTTPException(400, f'Unknown field: {field}')
            column = getattr(model, field)
            value = coerce(model.__table__.columns[field], raw)
            stmt = stmt.where(getattr(column, OPS[op])(value))
    if orderby:
        field, _, direction = orderby.partition(' ')
        if field not in names:
            raise HTTPException(400, f'Unknown field: {field}')
        column = getattr(model, field)
        stmt = stmt.order_by(column.desc() if direction.lower() == 'desc' else column.asc())
    return stmt.offset(skip).limit(top)


def to_dict(row, fields=None):
    data = {c.name: getattr(row, c.name) for c in row.__table__.columns}
    return {k: v for k, v in data.items() if k in fields} if fields else data