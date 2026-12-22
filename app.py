"""OpenPulse dashboard. Theme (light/dark) is switched in the app's Settings menu."""
import time

import pandas as pd
import plotly.express as px
import streamlit as st

from config import settings
from core.database import Database
from core.exporter import to_csv, to_json
from core.scheduler import load_demo, run_extraction

st.set_page_config(page_title="OpenPulse", page_icon="assets/logo.png", layout="wide")
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;600;800&display=swap');
h1,h2,h3,p,label,button,input {font-family:'Manrope',sans-serif}
[data-testid="stMetric"] {border-top:3px solid #0F9D8A; padding-top:.6rem}
</style>""", unsafe_allow_html=True)

st.sidebar.image("assets/logo.png", width=56)
st.sidebar.title("OpenPulse")
page = st.sidebar.radio("View", ["Overview", "Records", "Activity"])
demo = st.sidebar.toggle("Demo mode", value=True)
db = Database(settings.DEMO_DB_PATH if demo else settings.DB_PATH)

if demo:
    if not db.records():
        load_demo(db)
    st.info("Demo mode: every record below is invented sample data.")
else:
    st.sidebar.caption("Edit config/sources.json to choose sources.")
    wait = 60 - (time.time() - st.session_state.get("last_run", 0))
    if st.sidebar.button("Run extraction now"):
        if wait > 0:
            st.sidebar.warning(f"Please wait {int(wait) + 1} seconds before running again.")
        else:
            st.session_state.last_run = time.time()
            with st.spinner("Checking your sources"):
                st.session_state.messages = run_extraction(db)
    for message in st.session_state.get("messages", []):
        st.sidebar.caption(message)

frame = pd.DataFrame(db.records())
history = pd.DataFrame(db.history())
st.title(page)
if frame.empty:
    st.write("No records yet. Run an extraction from the sidebar.")
    if not history.empty:
        st.dataframe(history, hide_index=True)
    st.stop()

if page == "Overview":
    cards = st.columns(4)
    cards[0].metric("Total records", len(frame))
    cards[1].metric("New", int((frame.change_status == "new").sum()))
    cards[2].metric("Updated", int((frame.change_status == "updated").sum()))
    cards[3].metric("Sources", frame.source.nunique())
    left, right = st.columns(2)
    counts = frame.category.value_counts().reset_index()
    left.subheader("Categories")
    left.plotly_chart(px.bar(counts, x="count", y="category", orientation="h",
                             color_discrete_sequence=["#0F9D8A"]))
    right.subheader("Extraction activity")
    runs = history.groupby("run_at", as_index=False)[["found", "new", "updated"]].sum()
    right.plotly_chart(px.line(runs, x="run_at", y=["found", "new", "updated"], markers=True))

elif page == "Records":
    search_col, cat_col, src_col = st.columns([2, 1, 1])
    search = search_col.text_input("Search title or description")
    categories = cat_col.multiselect("Category", sorted(frame.category.unique()))
    sources = src_col.multiselect("Source", sorted(frame.source.unique()))
    view = frame
    if search:
        text = view.title + " " + view.description
        view = view[text.str.contains(search, case=False, regex=False)]
    if categories:
        view = view[view.category.isin(categories)]
    if sources:
        view = view[view.source.isin(sources)]
    tabs = st.tabs(["All", "New", "Updated", "Unchanged"])
    for tab, status in zip(tabs, [None, "new", "updated", "unchanged"]):
        subset = view if status is None else view[view.change_status == status]
        tab.dataframe(subset[["record_id", "title", "source", "category", "published_date",
                              "change_status"]], hide_index=True)
    rows = view.to_dict("records")
    one, two = st.columns(2)
    one.download_button("Export CSV", to_csv(rows), "openpulse.csv", "text/csv")
    two.download_button("Export JSON", to_json(rows), "openpulse.json", "application/json")
    if rows:
        st.subheader("Record details")
        chosen = st.selectbox("Record", rows, format_func=lambda r: f"{r['record_id']}: {r['title']}")
        st.text(chosen["title"])
        st.text(chosen["description"] or "No description")
        st.link_button("Open original page", chosen["url"])
        st.json(chosen, expanded=False)
        for change in db.changes(chosen["record_id"]):
            st.text(f"Before {change['changed_at']}: {change['old_title']}\n"
                    f"{change['old_description']}")
    else:
        st.write("No records match these filters.")

else:
    st.dataframe(history.iloc[::-1], hide_index=True)
