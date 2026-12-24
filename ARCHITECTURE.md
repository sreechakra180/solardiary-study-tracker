# Architecture: SolarDiary: Study Tracker

## Overview

Students spread their study notes, deadlines and test plans over many apps, and lose sight of how much they really did. Logs study sessions, gives points for them and writes a diary entry for each one.

## Diagram

```mermaid
flowchart LR
  n0["Web pages<br/><small>Dashboard and forms</small>"]
  n1["Flask app<br/><small>app.py</small>"]
  n2["Trackers<br/><small>Sessions, tests, tasks</small>"]
  n3["Diary system<br/><small>Turns logs into text</small>"]
  n4["JSON files<br/><small>tracking_data/</small>"]
  n0 --> n1
  n1 --> n2
  n1 --> n3
  n2 --> n4
  n3 --> n4
```

## Components

| Component | Location | Responsibility |
|---|---|---|
| Web app | `app.py` | Routes and API |
| Page data | `web_data.py` | Connects pages to the trackers |
| Trackers | `tracking_systems.py` | Sessions, GATE, points |
| Assignments | `assignment_exam_tracker.py` | Courses, assignments, exams |
| Diary | `diary_system.py` | Turns sessions into entries |
| Templates | `templates/` | Pages |

## Data flow

1. Submit a session, assignment or test
2. The tracker saves it as JSON
3. Points are calculated and the level is updated
4. The diary system writes an entry
5. The dashboard adds it all up

## Key design decisions

- JSON files keep the data readable and easy to back up
- One generic page template serves four trackers

## Limitations and current status

**Status:** Completed - live tested locally

- Google Drive sync is a placeholder
- Diary text comes from templates
- One user only, with no login
- The app runs in debug mode and listens on the whole network (`host='0.0.0.0'`), and the session secret is fixed in the code
- Certain words, such as 'quantum' or 'proof', raise the diary points, so points measure words, not effort
