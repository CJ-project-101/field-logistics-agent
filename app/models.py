from datetime import date

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class Equipment(Base):
    __tablename__ = 'equipment'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    type: Mapped[str]
    site: Mapped[str]
    status: Mapped[str]  # operational | down | maintenance
    next_maintenance_due: Mapped[date]


class Shipment(Base):
    __tablename__ = 'shipments'
    id: Mapped[int] = mapped_column(primary_key=True)
    item: Mapped[str]
    destination_site: Mapped[str]
    status: Mapped[str]  # in_transit | delayed | delivered
    eta: Mapped[date]
    equipment_id: Mapped[int | None] = mapped_column(ForeignKey('equipment.id'))


class WorkOrder(Base):
    __tablename__ = 'work_orders'
    id: Mapped[int] = mapped_column(primary_key=True)
    equipment_id: Mapped[int] = mapped_column(ForeignKey('equipment.id'))
    description: Mapped[str]
    priority: Mapped[str]  # low | medium | high
    status: Mapped[str]  # open | in_progress | closed
    created_on: Mapped[date]