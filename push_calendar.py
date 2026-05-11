"""
push_calendar.py — Reads sessions.json and pushes unpushed sessions to Google Calendar.

Setup (one-time):
1. Go to https://console.cloud.google.com
2. Create a project → Enable "Google Calendar API"
3. Create OAuth 2.0 credentials (Desktop App) → Download as credentials.json
4. Place credentials.json in this folder
5. pip3 install google-auth google-auth-oauthlib google-api-python-client
6. Run this script — it'll open a browser to authenticate once
"""

import json
import os
from datetime import datetime, timezone
import pytz

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/calendar"]
SESSION_FILE = "sessions.json"
TOKEN_FILE = "token.json"
CREDENTIALS_FILE = "credentials.json"

# Emoji map for calendar event titles
EMOJI_MAP = {
    "YouTube": "📺",
    "Instagram": "📸",
    "Twitter": "🐦",
    "Reddit": "🤖",
    "Netflix": "🎬",
    "TikTok": "🎵",
    "LinkedIn": "💼",
    "Gmail": "📧",
    "Slack": "💬",
    "Discord": "🎮",
    "Xcode": "🛠",
    "VS Code": "💻",
    "Terminal": "⌨️",
    "Figma": "🎨",
    "Notion": "📝",
}

# Your local timezone (change if needed)
LOCAL_TZ = "America/Los_Angeles"


def get_calendar_service():
    creds = None

    if not os.path.exists(CREDENTIALS_FILE):
        print("❌ credentials.json not found!")
        print("   Download it from Google Cloud Console → APIs & Services → Credentials")
        print("   Place it in this folder and run again.")
        exit(1)

    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(TOKEN_FILE, "w") as token:
            token.write(creds.to_json())

    return build("calendar", "v3", credentials=creds)


def local_to_rfc3339(dt_str):
    """Convert 'YYYY-MM-DDTHH:MM:SS' local time to RFC3339 with timezone."""
    tz = pytz.timezone(LOCAL_TZ)
    dt = datetime.strptime(dt_str, "%Y-%m-%dT%H:%M:%S")
    dt_aware = tz.localize(dt)
    return dt_aware.isoformat()


def push_sessions():
    if not os.path.exists(SESSION_FILE):
        print("❌ sessions.json not found. Run tracker.py first.")
        return

    with open(SESSION_FILE, "r") as f:
        sessions = json.load(f)

    unpushed = [s for s in sessions if not s.get("pushed")]

    if not unpushed:
        print("✅ No new sessions to push.")
        return

    print(f"📅 Pushing {len(unpushed)} sessions to Google Calendar...\n")

    service = get_calendar_service()

    pushed_count = 0
    for session in sessions:
        if session.get("pushed"):
            continue

        activity = session["activity"]
        emoji = EMOJI_MAP.get(activity, "🖥")
        duration = session["duration_minutes"]
        title = f"{emoji} {activity} — {duration} min"

        event = {
            "summary": title,
            "description": f"Auto-logged by Screen Tracker\nApp: {activity}\nDuration: {duration} minutes",
            "start": {
                "dateTime": local_to_rfc3339(session["start"]),
                "timeZone": LOCAL_TZ,
            },
            "end": {
                "dateTime": local_to_rfc3339(session["end"]),
                "timeZone": LOCAL_TZ,
            },
            "colorId": get_color_id(activity),
            "transparency": "transparent",  # shows as "free" — doesn't block calendar
        }

        try:
            created = service.events().insert(calendarId="primary", body=event).execute()
            session["pushed"] = True
            session["calendar_event_id"] = created.get("id")
            pushed_count += 1
            print(f"  ✅ {title}")
            print(f"     {session['start']} → {session['end']}")
        except Exception as e:
            print(f"  ❌ Failed to push {activity}: {e}")

    with open(SESSION_FILE, "w") as f:
        json.dump(sessions, f, indent=2)

    print(f"\n🎉 Done! {pushed_count} sessions pushed to your Google Calendar.")


def get_color_id(activity):
    """Google Calendar color IDs 1-11."""
    color_map = {
        "YouTube": "11",    # red
        "Instagram": "6",   # tangerine
        "Twitter": "7",     # peacock
        "Reddit": "6",      # tangerine
        "Netflix": "11",    # red
        "TikTok": "1",      # lavender
        "LinkedIn": "9",    # blueberry
        "Slack": "5",       # banana
        "Discord": "3",     # grape
        "VS Code": "2",     # sage
        "Xcode": "2",       # sage
        "Terminal": "8",    # graphite
        "Figma": "4",       # flamingo
        "Notion": "8",      # graphite
    }
    return color_map.get(activity, "8")


if __name__ == "__main__":
    push_sessions()


checkup == > 2024-06-01: Added emoji icons to calendar event titles for better visual identification of activities.