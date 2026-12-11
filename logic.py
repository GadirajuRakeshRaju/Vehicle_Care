"""Pure calculations: mileage, drop warning, reminders, costs. No Streamlit here."""
import calendar
from datetime import date
from statistics import median

SOON_KM = 500
SOON_DAYS = 15
DOC_SOON_DAYS = 30
BASELINE_FILLS = 5   # compare with the median of up to this many earlier readings
MIN_BASELINE = 3     # need this many earlier readings before warning


def to_date(s):
    return date.fromisoformat(s)


def add_months(d, months):
    y, m = divmod(d.month - 1 + months, 12)
    y, m = d.year + y, m + 1
    return date(y, m, min(d.day, calendar.monthrange(y, m)[1]))


def odometer_error(existing, new_date, odo, start_odo=0):
    """Fuel odometer readings must rise with the date."""
    if odo < start_odo:
        return f"Odometer is below the vehicle's starting reading ({start_odo:,.0f} km)."
    for r in existing:
        d, o = to_date(r["date"]), r["odometer"]
        if o == odo:
            return f"A fill at {odo:,.0f} km is already logged."
        if d < new_date and o > odo:
            return f"An earlier fill on {d:%d %b %Y} shows {o:,.0f} km. Enter a higher reading."
        if d > new_date and o < odo:
            return f"A later fill on {d:%d %b %Y} shows {o:,.0f} km. Enter a lower reading."
    return None


def mileage(fills, drop_pct=15.0):
    """Full-tank method.

    Mileage is distance since the previous full tank divided by all litres added
    since then. Partial fills get no figure of their own; their litres carry to
    the next full tank. A 'missed' fill breaks the chain.
    Returns fills sorted by date with distance, kmpl, baseline, change and drop.
    """
    out, anchor, litres, history = [], None, 0.0, []
    for f in sorted(fills, key=lambda r: (r["date"], r["odometer"])):
        row = dict(f, distance=None, kmpl=None, baseline=None, change=None, drop=False)
        if f.get("missed"):
            anchor, litres = None, 0.0
        litres += f["litres"]
        if f["full_tank"]:
            if anchor is not None:
                row["distance"] = f["odometer"] - anchor
                row["kmpl"] = row["distance"] / litres
                recent = history[-BASELINE_FILLS:]
                if len(recent) >= MIN_BASELINE:
                    row["baseline"] = median(recent)
                    row["change"] = (row["kmpl"] / row["baseline"] - 1) * 100
                    row["drop"] = row["change"] <= -drop_pct
                history.append(row["kmpl"])
            anchor, litres = f["odometer"], 0.0
        out.append(row)
    return out


def average_mileage(calculated):
    """Total distance over total litres, only for stretches with a valid figure."""
    dist = sum(r["distance"] for r in calculated if r["kmpl"])
    used = sum(r["distance"] / r["kmpl"] for r in calculated if r["kmpl"])
    return dist / used if used else None


def latest_reading(calculated):
    return next((r for r in reversed(calculated) if r["kmpl"]), None)


def current_odometer(start_odo, fills, services):
    return max([start_odo, *(r["odometer"] for r in fills), *(r["odometer"] for r in services)])


def reminder_status(rem, odo, today):
    """Return (level, text). level is 'bad', 'warn' or 'ok'. Whichever limit hits first wins."""
    levels, parts = [], []
    if rem.get("due_km") is not None:
        left = rem["due_km"] - odo
        levels.append("bad" if left <= 0 else "warn" if left <= SOON_KM else "ok")
        parts.append(f"{-left:,.0f} km overdue" if left < 0 else f"{left:,.0f} km left")
    if rem.get("due_date"):
        days = (to_date(rem["due_date"]) - today).days
        levels.append("bad" if days < 0 else "warn" if days <= SOON_DAYS else "ok")
        parts.append(f"{-days} days overdue" if days < 0 else
                     "due today" if days == 0 else f"{days} days left")
    level = "bad" if "bad" in levels else "warn" if "warn" in levels else "ok"
    return level, " · ".join(parts)


def document_status(doc, today):
    days = (to_date(doc["expiry_date"]) - today).days
    if days < 0:
        return "bad", f"Expired {-days} days ago"
    if days <= DOC_SOON_DAYS:
        return "warn", "Expires today" if days == 0 else f"Expires in {days} days"
    return "ok", f"Valid for {days} days"


def latest_documents(docs):
    """Newest document of each type, so a renewed policy hides the old one."""
    newest = {}
    for d in docs:
        key = d["doc_type"]
        if key not in newest or d["expiry_date"] > newest[key]["expiry_date"]:
            newest[key] = d
    return sorted(newest.values(), key=lambda d: d["expiry_date"])


def _readings(start_odo, fills, services):
    pts = [(r["date"], r["odometer"]) for r in [*fills, *services]]
    return start_odo, sorted(pts)


def cost_summary(fills, services, docs):
    """Lifetime running cost per km.

    Distance runs from the first fuel fill to the highest reading. The first
    fill's cost is left out because that fuel drives km not yet covered.
    Only services and documents dated on or after the first fill are counted.
    """
    ordered = sorted(fills, key=lambda r: (r["date"], r["odometer"]))
    if not ordered:
        return None
    first = ordered[0]
    end = max(r["odometer"] for r in [*ordered, *services])
    distance = end - first["odometer"]
    if distance <= 0:
        return None
    fuel = sum(r["cost"] for r in ordered[1:])
    service = sum(r["cost"] for r in services if r["date"] >= first["date"])
    papers = sum(r["cost"] for r in docs if r["issue_date"] >= first["date"])
    total = fuel + service + papers
    return {"distance": distance, "fuel": fuel, "service": service, "documents": papers,
            "total": total, "per_km": total / distance, "fuel_per_km": fuel / distance}


def yearly_report(start_odo, fills, services, docs):
    """Money spent and distance covered per calendar year."""
    _, pts = _readings(start_odo, fills, services)
    years = sorted({r["date"][:4] for r in [*fills, *services]} | {d["issue_date"][:4] for d in docs})
    ordered = sorted(fills, key=lambda r: (r["date"], r["odometer"]))
    first = ordered[0] if ordered else None
    out, previous_end = [], None
    for y in years:
        in_year = [o for d, o in pts if d.startswith(y)]
        distance = 0
        if in_year:
            begin = previous_end if previous_end is not None else min(in_year)
            previous_end = max(max(in_year), begin)
            distance = previous_end - begin
        fuel = sum(r["cost"] for r in fills if r["date"].startswith(y))
        litres = sum(r["litres"] for r in fills if r["date"].startswith(y))
        service = sum(r["cost"] for r in services if r["date"].startswith(y))
        papers = sum(r["cost"] for r in docs if r["issue_date"].startswith(y))
        total = fuel + service + papers
        # Same rule as cost_summary: the very first fill is not part of per-km cost.
        skip = first["cost"] if first and first["date"].startswith(y) else 0
        out.append({"year": y, "distance": distance, "litres": litres, "fuel": fuel,
                    "service": service, "documents": papers, "total": total,
                    "per_km": (total - skip) / distance if distance > 0 else None})
    return out
