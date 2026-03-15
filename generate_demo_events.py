import random
import datetime as dt
from auth_google import get_service

SCOPES = ["https://www.googleapis.com/auth/calendar"]
TIMEZONE = "America/New_York"

DEMO_CALENDAR_ID = "bbce7445eda785090e016e002a05fe55a7d654df5275305ede3145ad356759fb@group.calendar.google.com"

def random_time_block(day: dt.date):
    start_hour = random.randint(8, 20)
    start_min = random.choice([0, 15, 30, 45])
    duration_hours = random.choice([0.5, 1, 1.5, 2])

    start_dt = dt.datetime.combine(day, dt.time(start_hour, start_min))
    end_dt = start_dt + dt.timedelta(hours=duration_hours)
    return start_dt, end_dt

def main():
    service = get_service(SCOPES)

    titles = [
        "Study Session", "Gym", "Errands", "Meal Prep",
        "Homework", "Reading", "Walk", "Project Work",
        "Cleaning", "Relax/Break", "Work Shift"
    ]

    start_date = dt.date.today() - dt.timedelta(days=30)
    days = 60
    created = 0

    for i in range(days):
        day = start_date + dt.timedelta(days=i)

        for _ in range(random.randint(0, 3)):
            title = random.choice(titles)
            start_dt, end_dt = random_time_block(day)

            event = {
                "summary": f"[DEMO] {title}",
                "start": {"dateTime": start_dt.isoformat(), "timeZone": TIMEZONE},
                "end": {"dateTime": end_dt.isoformat(), "timeZone": TIMEZONE},
                "description": "Generated demo event for DIY project testing.",
            }

            service.events().insert(calendarId=DEMO_CALENDAR_ID, body=event).execute()
            created += 1

    print(f"Created {created} demo events.")

if __name__ == "__main__":
    main()
