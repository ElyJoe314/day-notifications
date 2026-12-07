import os
import sys
import json
import requests
from datetime import datetime
from zoneinfo import ZoneInfo

TOPIC = "whsCalendarSchedule"
TIMEZONE = "America/Los_Angeles"

# Load JSON file
with open("schooldays.json", "r") as file:
    school_days = json.load(file)


def getDayType(date):
    matches = []
    for day_type, dates in school_days.items():
        if date in dates:
            matches.append(day_type)
    return matches


def getMessage(today):
    day_types = getDayType(today)
    if not day_types or "no school" in day_types:
        message = "There is no school today"
    elif "FINALS" in day_types:
        message = "There are FINALS today, Good Luck!"
    else:
        ordered_types = []
        for i in ["Collab", "Min", "A", "B"]:
            if i in day_types:
                ordered_types.append(i)
        message = f"Today is a {' '.join(ordered_types)} day"
    return message


def sendNotification(msg):
    now_local = datetime.now(ZoneInfo(TIMEZONE))
    title = now_local.strftime("%B %-d, %Y")  # use %#d on Windows
    response = requests.post(
        f"https://ntfy.sh/{TOPIC}",
        data=msg,
        headers={
            "Title": title,
            "Priority": "urgent"
        },
        timeout=10
    )
    if response.status_code == 200:
        print("Notification sent!")
    else:
        print("Failed:", response.status_code)
        sys.exit(1)


def main():
    now = datetime.now(ZoneInfo(TIMEZONE))
    minutes = now.hour * 60 + now.minute

    # On scheduled runs, only send if it's roughly 7:30 AM Pacific.
    # The other cron fires at 6:30 or 8:30 and gets skipped.
    if os.environ.get("GITHUB_EVENT_NAME") == "schedule":
        if not (7 * 60 + 15 <= minutes <= 8 * 60 + 15):
            print("Not the right time, skipping.")
            return

    today = now.strftime("%Y-%m-%d")
    sendNotification(getMessage(today))


if __name__ == "__main__":
    main()
