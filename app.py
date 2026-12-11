"""Vehicle Care: run with  streamlit run app.py"""
import streamlit as st

import db
import ui
from views import costs, dashboard, documents, fuel, services, vehicles

st.set_page_config(page_title="Vehicle Care", page_icon="🏍️", layout="wide")
db.init()
ui.inject_css()


def login_page():
    left, right = st.columns([1.15, 1], gap="large")
    with left:
        ui.login_art()
    with right:
        st.write("")
        st.write("")
        sign_in, sign_up = st.tabs(["Log in", "Create account"])
        with sign_in:
            with st.form("login"):
                name = st.text_input("Username")
                password = st.text_input("Password", type="password")
                if st.form_submit_button("Log in", type="primary", width="stretch"):
                    user = db.verify_user(name, password)
                    if user:
                        st.session_state.user = user
                        st.rerun()
                    st.error("Wrong username or password.")
        with sign_up:
            with st.form("register"):
                name = st.text_input("Choose a username")
                password = st.text_input("Choose a password", type="password", help="At least 6 characters")
                again = st.text_input("Repeat the password", type="password")
                if st.form_submit_button("Create account", type="primary", width="stretch"):
                    if password != again:
                        st.error("The two passwords do not match.")
                    else:
                        user_id, error = db.create_user(name, password)
                        if error:
                            st.error(error)
                        else:
                            st.session_state.user = {"id": user_id, "username": name.strip()}
                            st.rerun()


def main_app():
    user = st.session_state.user
    mine = {v["id"]: v for v in db.vehicles(user["id"])}

    def page(module, title, icon, path, needs_vehicle=True, default=False):
        def run():
            vehicle = mine.get(st.session_state.get("vehicle_id"))
            if needs_vehicle and not vehicle:
                ui.title(title, "Add a vehicle to get started")
                st.page_link(pages["vehicles"], label="Go to My vehicles", icon="➕")
            else:
                module.render(vehicle)
        return st.Page(run, title=title, icon=icon, url_path=path, default=default)

    pages = {
        "dashboard": page(dashboard, "Dashboard", "🏁", "dashboard", default=True),
        "fuel": page(fuel, "Fuel and mileage", "⛽", "fuel"),
        "services": page(services, "Services", "🔧", "services"),
        "costs": page(costs, "Cost report", "💰", "costs"),
        "documents": page(documents, "Documents", "📄", "documents"),
        "vehicles": page(vehicles, "My vehicles", "🚗", "vehicles", needs_vehicle=False),
    }
    current = st.navigation(list(pages.values()))

    # A vehicle just added becomes the selected one (set before the widget is drawn).
    if "select_vehicle" in st.session_state:
        st.session_state.vehicle_id = st.session_state.pop("select_vehicle")
    if st.session_state.get("vehicle_id") not in mine:
        st.session_state.vehicle_id = next(iter(mine), None)
    else:
        st.session_state.vehicle_id = st.session_state.vehicle_id  # keep across pages

    with st.sidebar:
        if mine:
            st.selectbox("Vehicle", list(mine), format_func=lambda i: mine[i]["name"], key="vehicle_id")
        st.caption(f"Signed in as {user['username']}")
        if st.button("Log out", width="stretch"):
            st.session_state.clear()
            st.rerun()

    if "flash" in st.session_state:
        st.toast(st.session_state.pop("flash"), icon="✅")
    current.run()


if "user" in st.session_state:
    main_app()
else:
    login_page()
