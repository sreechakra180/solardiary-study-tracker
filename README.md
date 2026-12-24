# SolarDiary: Study Tracker

Logs study sessions, gives points for them and writes a diary entry for each one.

<!-- demo:start -->
[![Watch the demo of SolarDiary: Study Tracker](./demo-thumbnail.jpg)](https://drive.google.com/file/d/1cAPnlUYOxPQi7aSZ_UhKK7nvZewSUJFl/view)

**[Watch the video on Google Drive](https://drive.google.com/file/d/1cAPnlUYOxPQi7aSZ_UhKK7nvZewSUJFl/view)** (3:09, AI voice) · [Architecture](./ARCHITECTURE.md) · [Narration script](./DEMO_SCRIPT.md)

**Status:** Completed - live tested locally
<!-- demo:end -->

## The problem

Students spread their study notes, deadlines and test plans over many apps, and lose sight of how much they really did.

## What it does

- Study session log with points and levels
- Assignments and mock test planner
- Diary entries generated from each session
- Progress charts
- Voice command page

## How it works

```mermaid
flowchart LR
    n00["Web pages<br/>Dashboard and forms"]
    n10["Flask app<br/>app.py"]
    n20["Trackers<br/>Sessions, tests, tasks"]
    n21["Diary system<br/>Turns logs into text"]
    n30["JSON files<br/>tracking_data/"]
    n00 --> n10
    n10 --> n20
    n10 --> n21
    n20 --> n30
    n21 --> n30
```

## Components

| Part | Where | What it does |
|---|---|---|
| Web app | `app.py` | Routes and API |
| Page data | `web_data.py` | Connects pages to the trackers |
| Trackers | `tracking_systems.py` | Sessions, GATE, points |
| Assignments | `assignment_exam_tracker.py` | Courses, assignments, exams |
| Diary | `diary_system.py` | Turns sessions into entries |
| Templates | `templates/` | Pages |

## Design decisions

- JSON files keep the data readable and easy to back up
- One generic page template serves four trackers

## Run it

```
pip install flask flask-socketio flask-cors SpeechRecognition pyttsx3 pyaudio
python app.py
```

## Built with

Python, Flask, Socket.IO, JSON storage, Chart.js, Bootstrap

## Known limits

- Google Drive sync is a placeholder
- Diary text comes from templates
- One user only, with no login
