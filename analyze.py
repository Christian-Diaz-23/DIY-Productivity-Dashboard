import sqlite3
import pandas as pd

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

    print("\n=== Summary ===")
    print(f"Total events: {len(df)}")
    print(f"Total busy hours: {timed['duration_hours'].sum():.1f}")

    print("\nTop 5 busiest days (by # of events):")
    print(df.groupby("date")["id"].count().sort_values(ascending=False).head(5).to_string())

    print("\nTop 5 busiest days (by hours):")
    if not timed.empty:
        print(timed.groupby("date")["duration_hours"].sum().sort_values(ascending=False).head(5).round(2).to_string())
    else:
        print("No timed events found.")

if __name__ == "__main__":
    main()
