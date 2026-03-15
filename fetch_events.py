import datetime as dt
from auth_google import get_service
from db import init_db, upsert_events

SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]

DEMO_CALENDAR_ID = "bbce7445eda785090e016e002a05fe55a7d654df5275305ede3145ad356759fb@group.calendar.google.com"

def main():
    service = get_service(SCOPES)
    init_db()

    now = dt.datetime.utcnow()
    time_min = (now - dt.timedelta(days=90)).isoformat() + "Z"
    time_max = (now + dt.timedelta(days=90)).isoformat() + "Z"

    resp = service.events().list(
        calendarId=DEMO_CALENDAR_ID,
        timeMin=time_min,
        timeMax=time_max,
        singleEvents=True,
        orderBy="startTime",
        maxResults=2500,
    ).execute()

    items = resp.get("items", [])
    saved = upsert_events(DEMO_CALENDAR_ID, items)

    print(f"Fetched {len(items)} events. Saved {saved} into events.db")

if __name__ == "__main__":
    main()
