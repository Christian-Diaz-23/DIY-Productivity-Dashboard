import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

DB_PATH = "events.db"

def main():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM events", conn)
    conn.close()

    if df.empty:
        print("No events found.")
        return

    df["start"] = pd.to_datetime(df["start"], errors="coerce", utc=True)
    df["end"] = pd.to_datetime(df["end"], errors="coerce", utc=True)
    df = df.dropna(subset=["start", "end"])

    df["date"] = df["start"].dt.date
    timed = df[df["all_day"] == 0].copy()
    timed["duration_hours"] = (timed["end"] - timed["start"]).dt.total_seconds() / 3600

    # Chart 1: Events per day
    events_per_day = df.groupby("date")["id"].count().sort_index()
    plt.figure()
    plt.plot(events_per_day.index, events_per_day.values)
    plt.xticks(rotation=45)
    plt.title("Events per Day")
    plt.xlabel("Date")
    plt.ylabel("# of Events")
    plt.tight_layout()
    plt.savefig("chart_events_per_day.png", dpi=200)
    plt.close()

    # Chart 2: Busy hours per day
    hours_per_day = timed.groupby("date")["duration_hours"].sum().sort_index()
    plt.figure()
    plt.plot(hours_per_day.index, hours_per_day.values)
    plt.xticks(rotation=45)
    plt.title("Busy Hours per Day (Timed Events)")
    plt.xlabel("Date")
    plt.ylabel("Hours")
    plt.tight_layout()
    plt.savefig("chart_busy_hours_per_day.png", dpi=200)
    plt.close()

    print("✅ Saved charts:")
    print(" - chart_events_per_day.png")
    print(" - chart_busy_hours_per_day.png")

if __name__ == "__main__":
    main()
