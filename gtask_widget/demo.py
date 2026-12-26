"""In-memory stand-in for TasksClient, used by `--demo` and for screenshots."""

from __future__ import annotations

import copy
import itertools
from datetime import date, datetime, timedelta, timezone

from .i18n import tr
from .models import Task, TaskList, next_weekday, parse_due


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


class DemoClient:
    def __init__(self, today: date | None = None):
        t = today or date.today()
        d = timedelta
        self._ids = itertools.count(1)
        self._pos = itertools.count(1000)
        self._lists = [
            TaskList("mine", tr("demo.list_mine")),
            TaskList("work", tr("demo.list_work")),
            TaskList("groceries", tr("demo.list_groceries")),
        ]
        self._tasks: dict[str, list[Task]] = {l.id: [] for l in self._lists}
        hike = self._add("mine", tr("demo.t_hike"), due=t, notes=tr("demo.t_hike_notes"))
        self._add("mine", tr("demo.t_filter"), parent=hike)
        self._add("mine", tr("demo.t_lamp"), parent=hike)
        self._add("mine", tr("demo.t_mom"), due=t + d(1))
        self._add("mine", tr("demo.t_passport"), due=t - d(3), notes=tr("demo.t_passport_notes"))
        self._add("mine", tr("demo.t_book"))
        self._add("mine", tr("demo.t_dentist"), done=True)
        self._add("work", tr("demo.t_pr"), due=t)
        self._add("work", tr("demo.t_roadmap"), due=t + d(4), notes=tr("demo.t_roadmap_notes"))
        self._add("work", tr("demo.t_slides"), due=next_weekday(t, 4))
        self._add("work", tr("demo.t_design"))
        self._add("work", tr("demo.t_weekly"), done=True)
        for key in ("demo.g_milk", "demo.g_avocado", "demo.g_coffee", "demo.g_bread"):
            self._add("groceries", tr(key))
        self._add("groceries", tr("demo.g_eggs"), done=True)

    def _add(self, list_id, title, due=None, notes="", parent=None, done=False) -> str:
        tid = f"demo{next(self._ids)}"
        self._tasks[list_id].append(Task(
            id=tid, list_id=list_id, title=title, notes=notes, due=due, parent=parent,
            status="completed" if done else "needsAction", completed=_now() if done else "",
            position=f"{next(self._pos):020d}",
        ))
        return tid

    def _get(self, list_id: str, task_id: str) -> Task:
        for t in self._tasks[list_id]:
            if t.id == task_id:
                return t
        raise KeyError(task_id)

    # -- TasksClient interface ------------------------------------------------
    def list_tasklists(self):
        return copy.deepcopy(self._lists)

    def insert_tasklist(self, title):
        tl = TaskList(f"list{next(self._ids)}", title)
        self._lists.append(tl)
        self._tasks[tl.id] = []
        return copy.deepcopy(tl)

    def list_tasks(self, list_id):
        return copy.deepcopy(self._tasks.get(list_id, []))

    def insert_task(self, list_id, body, parent=None, previous=None):
        top = min((t.position for t in self._tasks[list_id]), default=f"{10**6:020d}")
        tid = f"demo{next(self._ids)}"
        task = Task(id=tid, list_id=list_id, title=body.get("title", ""), notes=body.get("notes", ""),
                    due=parse_due(body.get("due")), parent=parent, position=f"{int(top) - 1:020d}")
        self._tasks[list_id].append(task)
        return copy.deepcopy(task)

    def patch_task(self, list_id, task_id, body):
        t = self._get(list_id, task_id)
        if "title" in body:
            t.title = body["title"]
        if "notes" in body:
            t.notes = body["notes"] or ""
        if "due" in body:
            t.due = parse_due(body["due"])
        if "status" in body:
            t.status = body["status"]
            t.completed = _now() if t.status == "completed" else ""
        return copy.deepcopy(t)

    def delete_task(self, list_id, task_id):
        self._tasks[list_id] = [t for t in self._tasks[list_id] if t.id != task_id and t.parent != task_id]
