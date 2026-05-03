# 🖥 Screen Tracker → Google Calendar

Automatically logs what you do on your Mac and pushes sessions as events to Google Calendar — overlaid on top of your existing blocks.

---

## How it works

1. `tracker.py` runs in the background, polling your active app every 5 seconds
2. When you switch apps, it closes the previous session and starts a new one
3. Sessions are saved locally to `sessions.json`
4. `push_calendar.py` reads that file and creates Google Calendar events

---

## Setup

### 1. Install dependencies

```bash
pip3 install google-auth google-auth-oauthlib google-api-python-client pytz
```

### 2. Get Google Calendar API credentials

1. Go to [https://console.cloud.google.com](https://console.cloud.google.com)
2. Create a new project (or use existing)
3. Go to **APIs & Services → Library** → Search "Google Calendar API" → Enable it
4. Go to **APIs & Services → Credentials** → Create Credentials → **OAuth 2.0 Client ID**
5. Application type: **Desktop App**
6. Download the JSON → rename it to `credentials.json`
7. Place `credentials.json` in this folder

### 3. Grant Accessibility permission (for window title reading)

Go to **System Settings → Privacy & Security → Accessibility**
Add Terminal (or iTerm) and enable it.

---

## Usage

### Start tracking
```bash
python3 tracker.py
```
Runs silently in background. Press `Ctrl+C` to stop.

### Push to Google Calendar
```bash
python3 push_calendar.py
```
First run opens a browser for Google auth (one-time only).

---

## Customizing tracked apps

Edit `TRACKED_APPS` in `tracker.py`:

```python
TRACKED_APPS = {
    "YouTube": ["youtube.com", "YouTube"],
    "My App": ["myapp.com", "MyApp"],
    # add more...
}
```

Keywords are matched against both the **app name** and **window title** (case-insensitive).

---

## sessions.json format

```json
[
  {
    "activity": "YouTube",
    "start": "2026-05-03T15:12:00",
    "end": "2026-05-03T16:00:00",
    "duration_minutes": 48.0,
    "pushed": false
  }
]
```

---

## Autostart on login (optional)

Create a LaunchAgent so it runs automatically:

```bash
# Edit the path in com.screentracker.plist first, then:
cp com.screentracker.plist ~/Library/LaunchAgents/
launchctl load ~/Library/LaunchAgents/com.screentracker.plist
```

---

## Files

| File | Purpose |
|------|---------|
| `tracker.py` | Polls active window, logs sessions |
| `push_calendar.py` | Pushes sessions to Google Calendar |
| `sessions.json` | Local session log (auto-created) |
| `credentials.json` | Your Google API credentials (you provide) |
| `token.json` | OAuth token (auto-created after first auth) |
