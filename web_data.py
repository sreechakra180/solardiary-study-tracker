"""Glue between the Flask pages in app.py and the JSON trackers.

app.py was written against methods that the trackers never had, so every page and
form failed. These functions provide that data using the trackers' real methods.
"""
from collections import Counter
from datetime import datetime, timedelta

from assignment_exam_tracker import AssignmentType, PriorityLevel, Status
from mock_test_scheduler import MockTestSchedule


def _date(value):
    return value if isinstance(value, datetime) else datetime.fromisoformat(str(value))


def _label(value):
    """'Status.PENDING' and Enum members both become 'pending'."""
    return str(getattr(value, "value", value)).split(".")[-1].replace("_", " ").lower()


def sessions(storage):
    return sorted(storage.get_study_sessions(), key=lambda s: s.start_time, reverse=True)


def assignments(tracker, done=False):
    names = {c["course_id"]: c["course_name"] for c in tracker.course_manager.load_courses()}
    rows = []
    for a in tracker.load_assignments():
        finished = _label(a["status"]) in ("completed", "submitted", "graded")
        if finished == done:
            rows.append({"id": a["assignment_id"], "title": a["title"], "course": names.get(a["course_id"], a["course_id"]),
                         "due": _date(a["due_date"]), "priority": _label(a["priority"]), "marks": a.get("marks_obtained"), "max_marks": a["max_marks"]})
    return sorted(rows, key=lambda r: r["due"])


def courses(tracker):
    return [{"id": c["course_id"], "name": c["course_name"], "program": c["degree_program"], "credits": c["credits"]} for c in tracker.course_manager.load_courses()]


def add_assignment(tracker, form):
    levels = {_label(p): p for p in PriorityLevel}
    kinds = {_label(t): t for t in AssignmentType}
    return tracker.create_assignment(form["course"], kinds.get(form.get("assignment_type", "").lower(), next(iter(AssignmentType))), form["title"], form.get("description", ""),
                                     datetime.fromisoformat(form["due_date"]), levels.get(form.get("priority", "medium").lower(), next(iter(PriorityLevel))),
                                     float(form.get("max_marks", 100)), float(form.get("weightage", 10)))


def complete_assignment(tracker, assignment_id, marks):
    return tracker.update_assignment_status(assignment_id, Status.COMPLETED, marks_obtained=float(marks))


def mock_tests(scheduler, done=False):
    rows = [s for s in scheduler.load_schedules() if (s["status"] == "completed") == done]
    for r in rows:
        r["when"] = _date(r["scheduled_date"])
    return sorted(rows, key=lambda r: r["when"])


def schedule_mock_test(scheduler, form):
    test_id = f"mock_{datetime.now():%Y%m%d%H%M%S%f}"
    scheduler.add_mock_test_schedule(MockTestSchedule(
        test_id=test_id, scheduled_date=datetime.fromisoformat(form["scheduled_date"]), subject=form.get("subject", "Technical"),
        topics=form.get("topics", []), duration_minutes=int(form.get("duration_minutes", 180)), total_questions=int(form.get("total_questions", 65)),
        difficulty_level=form.get("difficulty_level", "medium").lower(), status="scheduled"))
    return test_id


def dashboard(profile, storage, tracker):
    """Everything dashboard.html prints."""
    all_sessions, level = sessions(storage), profile.get_level_progress()
    today = datetime.now().date()
    days = [today - timedelta(days=n) for n in range(6, -1, -1)]
    minutes = Counter()
    for s in all_sessions:
        minutes[s.start_time.date()] += s.duration_minutes
    subjects = Counter()
    for s in all_sessions:
        subjects[s.program.replace("_", " ")] += s.duration_minutes
    due = assignments(tracker)[:5]
    return dict(
        user={"level": level["level"], "current_xp": level["current_xp"], "xp_for_next_level": level["xp_needed"], "progress_percentage": round(level["progress_percentage"], 1),
              "total_xp": sum(s.xp_earned for s in all_sessions), "study_sessions_count": len(all_sessions), "total_study_time": round(sum(s.duration_minutes for s in all_sessions) / 60, 1),
              "study_streak": profile.profile.get("study_streak", 0), "last_study_date": all_sessions[0].start_time.strftime("%d %b %Y") if all_sessions else "Never",
              "achievements_count": 0, "recent_achievement": None},
        recent_sessions=[{"subject": s.topic, "duration": s.duration_minutes, "xp_earned": s.xp_earned, "date": s.start_time.strftime("%d %b, %H:%M")} for s in all_sessions[:5]],
        upcoming_deadlines=[{"title": a["title"], "subject": a["course"], "due_date": a["due"].strftime("%d %b %Y"), "priority": a["priority"]} for a in due],
        get_priority_class=lambda p: "table-danger" if p in ("high", "critical") else "",
        weekly_labels=[d.strftime("%a") for d in days], weekly_data=[round(minutes[d] / 60, 1) for d in days],
        subject_labels=list(subjects) or ["No sessions yet"], subject_data=[round(v / 60, 1) for v in subjects.values()] or [0])
