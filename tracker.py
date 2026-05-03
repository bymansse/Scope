"""
tracker.py — Watches active app/window on Mac every 5 seconds.
Detects sessions and logs them to sessions.json.
"""

import time
import json
import subprocess
import os
from datetime import datetime

POLL_INTERVAL = 5  # seconds
SESSION_GAP = 30   # seconds of inactivity before closing a session
LOG_FILE = "sessions.json"

# Apps/keywords to track (add more as needed)
TRACKED_APPS = {
    "YouTube": ["youtube.com", "YouTube"],
    "Instagram": ["instagram.com", "Instagram"],
    "Twitter": ["twitter.com", "x.com", "Twitter"],
    "Reddit": ["reddit.com", "Reddit"],
    "Netflix": ["netflix.com", "Netflix"],
    "TikTok": ["tiktok.com", "TikTok"],
    "LinkedIn": ["linkedin.com", "LinkedIn"],
    "Gmail": ["mail.google.com", "Gmail"],
    "Slack": ["Slack"],
    "Discord": ["Discord"],
    "Xcode": ["Xcode"],
    "VS Code": ["Visual Studio Code", "Code"],
    "Terminal": ["Terminal", "iTerm"],
    "Figma": ["Figma"],
    "Notion": ["Notion"],
    "Safari": ["Safari"],
    "Chrome": ["Google Chrome"],
}


def get_active_window():
    """Get the currently active app and window title on macOS."""
    script = '''
    tell application "System Events"
        set frontApp to name of first application process whose frontmost is true
        set frontWindow to ""
        try
            tell process frontApp
                set frontWindow to name of front window
            end try
        end try
        return frontApp & "|||" & frontWindow
    end tell
    '''
    try:
        result = subprocess.run(
            ["osascript", "-e", script],
            capture_output=True, text=True, timeout=3
        )
        output = result.stdout.strip()
        if "|||" in output:
            parts = output.split("|||")
            return parts[0].strip(), parts[1].strip()
        return output, ""
    except Exception as e:
        return None, None


def classify_activity(app_name, window_title):
    """Map app+window to a human-readable activity label."""
    combined = f"{app_name} {window_title}".lower()
    
    for label, keywords in TRACKED_APPS.items():
        for kw in keywords:
            if kw.lower() in combined:
                return label
    
    # Fallback: just use the app name
    return app_name if app_name else "Unknown"


def load_sessions():
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, "r") as f:
            return json.load(f)
    return []


def save_sessions(sessions):
    with open(LOG_FILE, "w") as f:
        json.dump(sessions, f, indent=2)


def format_time(ts):
    return datetime.fromtimestamp(ts).strftime("%Y-%m-%dT%H:%M:%S")


def run():
    print("🎯 Screen Tracker running... Press Ctrl+C to stop and push to Google Calendar.")
    print(f"   Polling every {POLL_INTERVAL}s | Session gap: {SESSION_GAP}s\n")

    sessions = load_sessions()

    current_activity = None
    session_start = None
    last_seen = None

    try:
        while True:
            app, window = get_active_window()
            if app is None:
                time.sleep(POLL_INTERVAL)
                continue

            activity = classify_activity(app, window)
            now = time.time()

            if activity != current_activity:
                # Close previous session
                if current_activity and session_start:
                    duration = int(last_seen - session_start)
                    if duration >= 30:  # only log sessions > 30s
                        session = {
                            "activity": current_activity,
                            "start": format_time(session_start),
                            "end": format_time(last_seen),
                            "duration_minutes": round(duration / 60, 1),
                            "pushed": False
                        }
                        sessions.append(session)
                        save_sessions(sessions)
                        print(f"  ✅ Logged: {current_activity} — {session['duration_minutes']} min  ({session['start']} → {session['end']})")

                # Start new session
                current_activity = activity
                session_start = now
                print(f"  👁  Now tracking: {activity}  ({app} | {window[:50]})")

            last_seen = now
            time.sleep(POLL_INTERVAL)

    except KeyboardInterrupt:
        # Close final session on exit
        if current_activity and session_start:
            duration = int(last_seen - session_start)
            if duration >= 30:
                session = {
                    "activity": current_activity,
                    "start": format_time(session_start),
                    "end": format_time(last_seen),
                    "duration_minutes": round(duration / 60, 1),
                    "pushed": False
                }
                sessions.append(session)
                save_sessions(sessions)

        print(f"\n\n📦 Tracker stopped. {len([s for s in sessions if not s['pushed']])} sessions ready to push.")
        print("   Run: python3 push_calendar.py")


if __name__ == "__main__":
    run()
