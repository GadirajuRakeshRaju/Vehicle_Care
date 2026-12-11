# Vehicle Care
Keep a bike or car healthy and cheap to run. Built with Streamlit and SQLite.

## Run
Needs Python 3.10 or newer.

    pip install -r requirements.txt
    streamlit run app.py

Windows: double-click `run.bat`. Mac/Linux: `./run.sh`.
Then open http://localhost:8501, choose **Create account**, and on **My vehicles**
click **Load sample data** to see every feature filled in.

## Features
| Requirement | Where |
|---|---|
| Add vehicles | My vehicles |
| Fuel log (litres, cost, odometer) | Fuel and mileage > Log a fill |
| Mileage per fill and trend chart | Fuel and mileage > Trend / History |
| Services and reminders by km or date | Services |
| Cost per km and yearly report (CSV) | Cost report |
| Insurance and pollution expiry list | Documents |
| Sudden mileage drop warning | Dashboard and Fuel and mileage |
| Login | First screen |

## How the numbers work
- **Mileage** = km since the last full tank / litres added since then. The first fill has no figure.
  Partial fills carry their litres to the next full tank. Tick "I forgot to log a fill" to avoid a false figure.
- **Drop warning**: a fill is flagged when it is 15% or more (adjustable per vehicle) below the median of up to
  5 earlier readings. At least 3 earlier readings are needed.
- **Cost per km** = (fuel + service + documents) / km since the first fill. The first fill's cost is excluded.
- **Reminders**: "due soon" means within 500 km or 15 days. Documents: within 30 days.
- Reminders and warnings show inside the app. It does not send emails or messages.

## Files
    app.py        login and navigation
    db.py         SQLite tables, password hashing, per-user access
    logic.py      all calculations
    ui.py         CSS and visual components
    demo.py       sample data
    views/        one file per screen
    tests/        run with: pytest

Data is saved in `vehicle_care.db` next to `app.py`. Refreshing the browser logs you out.
The login is meant for local or classroom use, not for a public server.
