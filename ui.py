"""Look and feel: CSS and small HTML components. All user text is escaped."""
from html import escape

import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Barlow:wght@400;500;600&family=Barlow+Condensed:wght@500;600;700&display=swap');
:root{--bg:#0B0F14;--panel:#121923;--panel2:#18212D;--line:#263243;--ink:#E8EEF4;--mute:#8E9DAF;
      --amber:#FFB020;--green:#34D399;--red:#FF5C6C;}
html,body,.stApp,.stApp p,.stApp label,.stApp input,.stApp button{font-family:'Barlow',system-ui,sans-serif;}
.stApp{background:
  radial-gradient(900px 500px at 85% -10%,rgba(255,176,32,.13),transparent 60%),
  radial-gradient(700px 500px at -10% 110%,rgba(56,140,255,.10),transparent 60%),var(--bg);}
.stApp h1,.stApp h2,.stApp h3{font-family:'Barlow Condensed','Arial Narrow',sans-serif;letter-spacing:.01em;}
[data-testid="stHeader"]{background:transparent;}
.block-container{padding-top:3.2rem;max-width:1180px;}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#111925,#0B0F14);border-right:1px solid var(--line);}
[data-testid="stForm"]{background:linear-gradient(160deg,rgba(24,33,45,.92),rgba(14,20,28,.92));
  border:1px solid var(--line);border-radius:18px;padding:1.4rem;box-shadow:0 18px 40px -24px #000;}
.stButton button,.stFormSubmitButton button,.stDownloadButton button{border-radius:10px;font-weight:600;
  transition:transform .15s,box-shadow .15s;}
.stButton button:hover,.stFormSubmitButton button:hover,.stDownloadButton button:hover{
  transform:translateY(-1px);box-shadow:0 8px 20px -10px var(--amber);}
button[kind="primary"],button[kind="primaryFormSubmit"]{background:linear-gradient(100deg,#FFC24D,#FF9500)!important;
  color:#1A1100!important;border:0!important;}
button[kind="primary"] p,button[kind="primaryFormSubmit"] p{color:#1A1100!important;}
.stTabs [aria-selected="true"]{color:var(--amber);}

.title{margin:0 0 1.2rem;}
.title h1{margin:0;padding:0;font-size:2.5rem;line-height:1.05;}
.title p{margin:.25rem 0 0;color:var(--mute);}

.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px;margin:.2rem 0 1.1rem;}
.card{position:relative;overflow:hidden;background:linear-gradient(160deg,var(--panel2),var(--panel));
  border:1px solid var(--line);border-radius:16px;padding:16px 18px;transition:transform .2s,border-color .2s;
  animation:rise .5s ease both;}
.card:hover{transform:translateY(-3px);border-color:#3A4A60;}
.card::before{content:"";position:absolute;left:0;top:0;bottom:0;width:3px;background:var(--tone,var(--amber));}
.card .k{color:var(--mute);font-size:.9rem;}
.card .v{font:700 2.1rem/1.1 'Barlow Condensed','Arial Narrow',sans-serif;margin:.3rem 0 .1rem;}
.card .s{color:var(--mute);font-size:.85rem;}
.ok{--tone:var(--green);} .warn{--tone:var(--amber);} .bad{--tone:var(--red);}

.row{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;
  background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:12px 16px;margin-bottom:8px;}
.row b{font-size:1.05rem;} .row small{display:block;color:var(--mute);}
.pill{border:1px solid var(--tone,var(--mute));color:var(--tone,var(--mute));border-radius:99px;padding:3px 12px;font-size:.85rem;
  font-weight:600;white-space:nowrap;background:color-mix(in srgb,var(--tone,var(--mute)) 12%,transparent);}

.alert{border:1px solid var(--red);background:linear-gradient(100deg,rgba(255,92,108,.18),rgba(255,92,108,.05));
  border-radius:16px;padding:16px 20px;margin-bottom:1.1rem;animation:pulse 2.2s ease-in-out infinite;}
.alert b{font:700 1.45rem 'Barlow Condensed','Arial Narrow',sans-serif;color:#FF8691;}
.alert p{margin:.3rem 0 0;}

.hero{display:flex;gap:28px;align-items:center;flex-wrap:wrap;justify-content:space-between;
  background:linear-gradient(120deg,#172130,#0F151E);border:1px solid var(--line);border-radius:22px;
  padding:22px 28px;margin-bottom:1.1rem;}
.hero h2{margin:0;padding:0;font-size:2rem;} .hero p{color:var(--mute);margin:.1rem 0 .9rem;}
.odo{display:flex;gap:4px;align-items:flex-end;}
.odo span{font:700 2rem/1 'Barlow Condensed','Arial Narrow',monospace;width:1.9rem;padding:.55rem 0;text-align:center;
  background:linear-gradient(#05070A,#1B2533 50%,#05070A);border:1px solid var(--line);border-radius:6px;}
.odo em{font-style:normal;color:var(--mute);margin-left:8px;}
.gauge{width:230px;max-width:100%;text-align:center;}
.gauge .arc{stroke-dasharray:var(--len) 252;animation:sweep 1.2s cubic-bezier(.2,.8,.2,1) both;}

.brand{font:700 clamp(2.6rem,5vw,4.2rem)/.98 'Barlow Condensed','Arial Narrow',sans-serif;margin:.6rem 0 1rem;}
.brand i{font-style:normal;color:var(--amber);}
.lead{color:var(--mute);font-size:1.1rem;max-width:30rem;}
.speedo{width:min(360px,100%);display:block;margin-top:1rem;}
.needle{transform-origin:150px 150px;animation:needle 2.4s cubic-bezier(.3,1.3,.4,1) both;}
.road{height:6px;margin-top:6px;max-width:360px;border-radius:3px;
  background:repeating-linear-gradient(90deg,var(--amber) 0 26px,transparent 26px 48px);
  animation:drive 1s linear infinite;}

@keyframes rise{from{opacity:0;transform:translateY(10px);}}
@keyframes pulse{50%{box-shadow:0 0 26px -6px var(--red);}}
@keyframes sweep{from{stroke-dasharray:0 252;}}
@keyframes needle{from{transform:rotate(-120deg);}to{transform:rotate(38deg);}}
@keyframes drive{to{background-position:48px 0;}}
.needle{transform:rotate(38deg);}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important;}}
@media (max-width:640px){.speedo,.road{display:none;}.title h1{font-size:2rem;}.odo span{width:1.5rem;font-size:1.6rem;}}
</style>
"""


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def html(markup):
    st.markdown(markup, unsafe_allow_html=True)


def title(heading, sub):
    html(f'<div class="title"><h1>{escape(heading)}</h1><p>{escape(sub)}</p></div>')


def cards(items):
    """items: (label, value, note, tone)"""
    body = "".join(
        f'<div class="card {tone}"><div class="k">{escape(k)}</div><div class="v">{escape(v)}</div>'
        f'<div class="s">{escape(s)}</div></div>' for k, v, s, tone in items)
    html(f'<div class="grid">{body}</div>')


def status_row(heading, sub, pill, level):
    html(f'<div class="row {level}"><div><b>{escape(heading)}</b><small>{escape(sub)}</small></div>'
         f'<span class="pill">{escape(pill)}</span></div>')


def drop_alert(r):
    html('<div class="alert"><b>⚠ Mileage dropped suddenly</b>'
         f'<p>Latest fill gave <strong>{r["kmpl"]:.1f} km/l</strong>, {abs(r["change"]):.0f}% below your recent '
         f'typical {r["baseline"]:.1f} km/l.</p><p>Check tyre pressure, air filter, spark plug or injectors, '
         'brake drag and chain tension. Also confirm the litres and odometer were typed correctly.</p></div>')


def hero(vehicle, odo, kmpl, best, dropped):
    digits = "".join(f"<span>{c}</span>" for c in f"{int(odo):06d}")
    frac = min(kmpl / (best * 1.1), 1) if kmpl else 0
    colour = "#FF5C6C" if dropped else "#34D399"
    value = f"{kmpl:.1f}" if kmpl else "--"
    gauge = (
        '<div class="gauge"><svg viewBox="0 0 200 125" role="img" aria-label="Latest mileage">'
        '<path d="M20 105 A80 80 0 0 1 180 105" fill="none" stroke="#263243" stroke-width="14" stroke-linecap="round"/>'
        + (f'<path class="arc" style="--len:{frac * 252:.0f}" d="M20 105 A80 80 0 0 1 180 105" fill="none" '
           f'stroke="{colour}" stroke-width="14" stroke-linecap="round"/>' if frac else "")
        + f'<text x="100" y="95" text-anchor="middle" fill="#E8EEF4" font-size="38" font-weight="700" '
          f'font-family="Barlow Condensed,Arial Narrow">{value}</text>'
          '<text x="100" y="117" text-anchor="middle" fill="#8E9DAF" font-size="12">km/l, latest fill</text></svg></div>')
    sub = " · ".join(x for x in (vehicle["kind"], vehicle["fuel_type"], vehicle["reg_no"]) if x)
    html(f'<div class="hero"><div><h2>{escape(vehicle["name"])}</h2><p>{escape(sub)}</p>'
         f'<div class="odo">{digits}<em>km</em></div></div>{gauge}</div>')


def login_art():
    ticks = "".join(
        f'<line x1="150" y1="34" x2="150" y2="48" stroke="{"#FF5C6C" if a > 80 else "#8E9DAF"}" '
        f'stroke-width="3" transform="rotate({a} 150 150)"/>' for a in range(-120, 121, 20))
    html('<div class="brand">Run it healthy.<br><i>Run it cheap.</i></div>'
         '<p class="lead">Fuel, mileage, services and papers for your bike or car, kept in one place.</p>'
         '<svg class="speedo" viewBox="0 0 300 230" aria-hidden="true">'
         '<path d="M46 210 A120 120 0 1 1 254 210" fill="none" stroke="#263243" stroke-width="10" stroke-linecap="round"/>'
         f'{ticks}<g class="needle"><line x1="150" y1="165" x2="150" y2="55" stroke="#FFB020" '
         'stroke-width="5" stroke-linecap="round"/></g><circle cx="150" cy="150" r="13" fill="#FFB020"/></svg>'
         '<div class="road"></div>')
