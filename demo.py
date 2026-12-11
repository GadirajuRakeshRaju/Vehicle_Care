"""Sample data so every screen has something to show. Dates are relative to today."""
from datetime import date, timedelta

import db
from logic import add_months


def load(user_id):
    today = date.today()
    vid = db.add_vehicle(user_id, name="Demo Bike", kind="Bike", reg_no="DEMO-0001",
                         fuel_type="Petrol", start_odo=12000, drop_pct=15)
    # km per litre for each fill; the last one is a sudden drop
    kmpl = [48.5, 47.8, 49.1, 48.2, 47.5, 48.8, 46.9, 48.0, 47.4, 48.3, 47.9, 38.6]
    odo, day = 12050.0, today - timedelta(days=15 * len(kmpl) + 5)
    db.add("fuel", user_id, vid, date=day.isoformat(), odometer=odo, litres=8.0,
           cost=860.0, full_tank=1, missed=0)
    for i, k in enumerate(kmpl):
        litres = round(6.4 + (i % 4) * 0.35, 2)
        odo = round(odo + litres * k)
        day += timedelta(days=15)
        db.add("fuel", user_id, vid, date=day.isoformat(), odometer=odo, litres=litres,
               cost=round(litres * (106 + i * 0.25)), full_tank=1, missed=0)
    db.add("services", user_id, vid, date=(today - timedelta(days=95)).isoformat(),
           title="General service", odometer=13800, cost=1450, notes="Oil, filter, brake check")
    db.add("reminders", user_id, vid, title="General service", due_km=16800,
           due_date=add_months(today - timedelta(days=95), 6).isoformat(),
           every_km=3000, every_months=6)
    db.add("reminders", user_id, vid, title="Chain lube", due_km=odo + 200,
           due_date=None, every_km=500, every_months=None)
    for kind, left, cost in (("Insurance", 210, 1850), ("Pollution (PUC)", 12, 100)):
        db.add("documents", user_id, vid, doc_type=kind, number="",
               issue_date=(today - timedelta(days=150)).isoformat(),
               expiry_date=(today + timedelta(days=left)).isoformat(), cost=cost)
    return vid
