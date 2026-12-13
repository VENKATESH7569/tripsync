import json
import os
from datetime import date
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from tripsync.exports import outputs, route_map
from tripsync.plan import itinerary, matrix, model_suggestions
from tripsync.store import Trips

load_dotenv()
st.set_page_config(page_title="TripSync | Group route book")
cfg = json.loads(Path(os.getenv("TRIP_CATALOG", "config/lake.json")).read_text())
places = cfg["places"]
trips = Trips(Path(os.getenv("WORK_HOME", ".work")))
base = os.getenv("TRIP_PUBLIC_URL", "http://127.0.0.1:8501").rstrip("/")
st.title("TripSync")
st.write(
    "Meet the group's must-sees without breaking anyone's driving limit, dietary needs or no-go list."
)
join = st.query_params.get("join")
owner = st.query_params.get("manage")
try:
    if join:
        st.subheader("Your preferences")
        with st.expander("Optional natural-language suggestions"):
            text = st.text_input("Describe stops you might like")
            consent = st.checkbox(
                "Allow sending these words to a configured hosted model"
            )
            if st.button("Suggest stop names"):
                st.write(
                    [places[k]["name"] for k in model_suggestions(text, cfg, consent)]
                )
        with st.form("preferences"):
            name = st.text_input("Group nickname (not your full name)", max_chars=40)
            must = st.multiselect(
                "Must-see stops", list(places), format_func=lambda k: places[k]["name"]
            )
            no = st.multiselect(
                "No-go activities",
                sorted({t for p in places.values() for t in p["tags"]}),
            )
            food = st.multiselect(
                "Required food options",
                sorted({t for p in places.values() for t in p["food"]}),
            )
            drive = st.slider("Maximum driving minutes per day", 15, 480, 120, 15)
            pace = st.slider("Maximum stops per day", 1, 3, 2)
            if st.form_submit_button("Submit preferences"):
                trips.member_submit(
                    join,
                    {
                        "name": name.strip(),
                        "must": must,
                        "no": no,
                        "food": food,
                        "drive": drive,
                        "pace": pace,
                    },
                    cfg,
                )
                st.success("Preferences saved for the organiser.")
    elif owner:
        details, prefs = trips.owner_view(owner)
        st.write(
            f"{len(prefs)} traveller submissions. Share the preference link, not this organiser link."
        )
        st.code(base + "/?join=" + details["invite"])
        live = st.checkbox(
            "Use my configured OSRM service (send catalogue coordinates)"
        )
        shared = st.number_input(
            "Additional shared cost (EUR cents)", min_value=0, value=0
        )
        if st.button("Build group itinerary"):
            st.session_state.pop("result", None)
            st.session_state["result"] = (
                itinerary(cfg, prefs, details["days"], matrix(cfg, live), shared),
                date.fromisoformat(details["start"]),
                "OSRM durations; catalogue prices are estimates."
                if live
                else cfg["source"],
            )
    else:
        if st.button("Run example", type="primary"):
            prefs = [
                {
                    "name": "Walker",
                    "must": ["island"],
                    "no": ["museum"],
                    "food": ["vegetarian"],
                    "drive": 100,
                    "pace": 2,
                },
                {
                    "name": "Gardener",
                    "must": ["garden"],
                    "no": [],
                    "food": [],
                    "drive": 120,
                    "pace": 3,
                },
            ]
            st.session_state["result"] = (
                itinerary(cfg, prefs, 3, matrix(cfg)),
                date(2030, 5, 5),
                cfg["source"],
            )
        with st.expander("Create a shared trip"):
            start = st.date_input("Start date")
            days = st.number_input("Trip days", 1, 7, 3)
            if st.button("Create invitation links"):
                token, invite = trips.create(start, days)
                st.text("Private organiser link:")
                st.code(base + "/?manage=" + token)
                st.text("Share with travellers:")
                st.code(base + "/?join=" + invite)
    if not join and "result" in st.session_state:
        plan, start, source = st.session_state["result"]
        st.subheader("Group route book")
        lines, pdf, ics = outputs(cfg, plan, start, source)
        st.caption(source)
        st.image(
            route_map(cfg, plan),
            caption="North-up route schematic; lines connect stops, not roads.",
        )
        for line in lines[2:]:
            st.text(line)
        a, b = st.columns(2)
        a.download_button("Download PDF", pdf, "itinerary.pdf")
        b.download_button("Calendar (.ics)", ics, "itinerary.ics")
except ValueError as exc:
    st.error(str(exc))
