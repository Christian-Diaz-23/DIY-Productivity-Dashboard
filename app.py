import sqlite3
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt

DB_PATH = "events.db"

st.set_page_config(page_title="DIY Productivity Dashboard", layout="wide")
st.title("DIY Productivity Dashboard (Google Calendar API + SQLite)")

@st.cache_data
def load_data():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM events", conn)
    conn.close()

    if df.empty:
        return df

    # Normalize timezones
    df["start"] = pd.to_datetime(df["start"], errors="coerce", utc=True)
    df["end"] = pd.to_datetime(df["end"], errors="coerce", utc=True)
    df = df.dropna(subset=["start", "end"]).copy()

    df["date"] = df["start"].dt.date
    df["weekday"] = df["start"].dt.day_name()
    df["is_weekend"] = df["start"].dt.weekday >= 5

    timed = df[df["all_day"] == 0].copy()
    timed["duration_hours"] = (timed["end"] - timed["start"]).dt.total_seconds() / 3600.0

    return df, timed

loaded = load_data()
if isinstance(loaded, tuple):
    df, timed = loaded
else:
    df = loaded
    timed = pd.DataFrame()

if df.empty:
    st.warning("No events found in events.db. Run: python fetch_events.py")
    st.stop()

# ---- Filters ----
min_date = df["date"].min()
max_date = df["date"].max()

st.sidebar.header("Filters")
date_range = st.sidebar.date_input("Date range", (min_date, max_date))

# Handle single-date selection edge case
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date = date_range
    end_date = date_range

mask = (df["date"] >= start_date) & (df["date"] <= end_date)
df_f = df[mask].copy()
timed_f = timed[(timed["date"] >= start_date) & (timed["date"] <= end_date)].copy()

# ---- Metrics ----
total_events = len(df_f)
total_hours = float(timed_f["duration_hours"].sum()) if not timed_f.empty else 0.0
avg_events_day = (df_f.groupby("date")["id"].count().mean()) if total_events else 0.0
avg_hours_day = (timed_f.groupby("date")["duration_hours"].sum().mean()) if total_hours else 0.0

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Events", f"{total_events}")
c2.metric("Total Busy Hours (timed)", f"{total_hours:.1f}")
c3.metric("Avg Events / Day", f"{avg_events_day:.2f}")
c4.metric("Avg Busy Hours / Day", f"{avg_hours_day:.2f}")

st.divider()

# ---- Charts ----
left, right = st.columns(2)

with left:
    st.subheader("Events per Day")
    events_per_day = df_f.groupby("date")["id"].count().sort_index()
    fig = plt.figure()
    plt.plot(events_per_day.index, events_per_day.values)
    plt.xticks(rotation=45)
    plt.xlabel("Date")
    plt.ylabel("# of Events")
    plt.tight_layout()
    st.pyplot(fig)

with right:
    st.subheader("Busy Hours per Day (Timed Events)")
    hours_per_day = timed_f.groupby("date")["duration_hours"].sum().sort_index() if not timed_f.empty else pd.Series(dtype=float)
    fig = plt.figure()
    if len(hours_per_day) > 0:
        plt.plot(hours_per_day.index, hours_per_day.values)
    plt.xticks(rotation=45)
    plt.xlabel("Date")
    plt.ylabel("Hours")
    plt.tight_layout()
    st.pyplot(fig)

st.divider()

# ---- Weekday vs Weekend quick insight ----
st.subheader("Weekday vs Weekend")
w1, w2 = st.columns(2)

weekday_events = df_f[~df_f["is_weekend"]]
weekend_events = df_f[df_f["is_weekend"]]

w1.write(f"**Weekday events:** {len(weekday_events)}")
w2.write(f"**Weekend events:** {len(weekend_events)}")

if not timed_f.empty:
    weekday_hours = timed_f[~timed_f["is_weekend"]]["duration_hours"].sum()
    weekend_hours = timed_f[timed_f["is_weekend"]]["duration_hours"].sum()
    w1.write(f"**Weekday busy hours:** {weekday_hours:.1f}")
    w2.write(f"**Weekend busy hours:** {weekend_hours:.1f}")

st.divider()

# ---- Raw data table ----
st.subheader("Event Data (Filtered)")
show_cols = ["summary", "start", "end", "all_day", "weekday"]
st.dataframe(df_f[show_cols].sort_values("start", ascending=False), use_container_width=True)
