from datetime import date, timedelta

from sqlalchemy import select

from .database import SessionLocal
from .models import Equipment, Shipment, WorkOrder


async def seed():
    async with SessionLocal() as s:
        if (await s.execute(select(Equipment).limit(1))).first():
            return
        today = date.today()
        eq = [
            Equipment(name='Pump P-101', type='pump', site='Rig Alpha', status='operational', next_maintenance_due=today - timedelta(days=12)),
            Equipment(name='Compressor C-204', type='compressor', site='Rig Alpha', status='operational', next_maintenance_due=today + timedelta(days=30)),
            Equipment(name='Generator G-310', type='generator', site='Rig Bravo', status='down', next_maintenance_due=today - timedelta(days=3)),
            Equipment(name='Separator S-415', type='separator', site='Platform Delta', status='operational', next_maintenance_due=today + timedelta(days=5)),
            Equipment(name='Pump P-102', type='pump', site='Platform Delta', status='maintenance', next_maintenance_due=today - timedelta(days=20)),
        ]
        s.add_all(eq)
        await s.flush()
        s.add_all([
            Shipment(item='Seal kit SK-22', destination_site='Rig Alpha', status='delayed', eta=today + timedelta(days=9), equipment_id=eq[0].id),
            Shipment(item='Bearing set B-7', destination_site='Rig Bravo', status='in_transit', eta=today + timedelta(days=2), equipment_id=eq[2].id),
            Shipment(item='Valve V-88', destination_site='Platform Delta', status='delayed', eta=today + timedelta(days=14), equipment_id=eq[4].id),
        ])
        s.add(WorkOrder(equipment_id=eq[2].id, description='Generator trips under load', priority='high', status='open', created_on=today - timedelta(days=4)))
        await s.commit()