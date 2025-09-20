#!/usr/bin/env python3
import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

DATA_FILE = Path(__file__).with_name("tasks.json")


def load_tasks():
    if DATA_FILE.exists():
        with DATA_FILE.open() as f:
            return json.load(f)
    return []


def save_tasks(tasks):
    with DATA_FILE.open("w") as f:
        json.dump(tasks, f, indent=2)


def next_id(tasks):
    return (max((t["id"] for t in tasks), default=0) + 1)


def cmd_add(args):
    tasks = load_tasks()
    task = {
        "id": next_id(tasks),
        "text": args.text,
        "done": False,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "due": args.due,
        "priority": args.priority,
    }
    tasks.append(task)
    save_tasks(tasks)
    print(f"Added #{task['id']}: {task['text']}")


def cmd_list(args):
    tasks = load_tasks()
    if not args.all:
        tasks = [t for t in tasks if not t["done"]]

    if args.sort == "due":
        tasks.sort(key=lambda t: (t["due"] is None, t["due"]))
    elif args.sort == "priority":
        order = {"high": 0, "med": 1, "low": 2, None: 3}
        tasks.sort(key=lambda t: order.get(t.get("priority"), 3))
    else:
        tasks.sort(key=lambda t: t["id"])

    if not tasks:
        print("No tasks to show.")
        return

    for t in tasks:
        status = "✓" if t["done"] else "•"
        due = f" (due {t['due']})" if t.get("due") else ""
        pr = f" [{t['priority']}]" if t.get("priority") else ""
        print(f"{status} #{t['id']}{pr}{due} - {t['text']}")


def cmd_done(args):
    tasks = load_tasks()
    for t in tasks:
        if t["id"] == args.id:
            t["done"] = True
            save_tasks(tasks)
            print(f"Marked #{args.id} as done.")
            return
    print(f"No task with id #{args.id} found.", file=sys.stderr)
    sys.exit(1)


def cmd_delete(args):
    tasks = load_tasks()
    new_tasks = [t for t in tasks if t["id"] != args.id]
    if len(new_tasks) == len(tasks):
        print(f"No task with id #{args.id} found.", file=sys.stderr)
        sys.exit(1)
    save_tasks(new_tasks)
    print(f"Deleted #{args.id}.")


def cmd_clear(args):
    tasks = load_tasks()
    if args.done:
        tasks = [t for t in tasks if not t["done"]]
        save_tasks(tasks)
        print("Cleared all completed tasks.")
    else:
        save_tasks([])
        print("Cleared ALL tasks.")


def main():
    parser = argparse.ArgumentParser(prog="todo", description="Simple CLI todo app")
    sub = parser.add_subparsers(required=True)

    p_add = sub.add_parser("add", help="Add a new task")
    p_add.add_argument("text", help="Task description")
    p_add.add_argument("-p", "--priority", choices=["low", "med", "high"])
    p_add.add_argument("--due", help="Due date YYYY-MM-DD")
    p_add.set_defaults(func=cmd_add)

    p_list = sub.add_parser("list", help="List tasks")
    p_list.add_argument("-a", "--all", action="store_true", help="Include completed tasks")
    p_list.add_argument("--sort", choices=["id", "due", "priority"], default="id")
    p_list.set_defaults(func=cmd_list)

    p_done = sub.add_parser("done", help="Mark a task as done")
    p_done.add_argument("id", type=int)
    p_done.set_defaults(func=cmd_done)

    p_delete = sub.add_parser("delete", help="Delete a task by id")
    p_delete.add_argument("id", type=int)
    p_delete.set_defaults(func=cmd_delete)

    p_clear = sub.add_parser("clear", help="Clear tasks")
    p_clear.add_argument("--done", action="store_true", help="Only clear completed tasks")
    p_clear.set_defaults(func=cmd_clear)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
