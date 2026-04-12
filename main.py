import json
from datetime import datetime
from pathlib import Path

FILE_NAME = Path("tasks.json")

def load_tasks():
    if not FILE_NAME.exists():
        return []
    try:
        with FILE_NAME.open("r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []

def save_tasks(tasks):
    with FILE_NAME.open("w", encoding="utf-8") as f:
        json.dump(tasks, f, indent=2)

def next_id(tasks):
    return max((task["id"] for task in tasks), default=0) + 1

def parse_date(date_str):
    return datetime.strptime(date_str, "%Y-%m-%d")

def days_left(deadline_str):
    deadline = parse_date(deadline_str)
    today = datetime.now()
    return (deadline.date() - today.date()).days

def urgency_score(task):
    if task.get("completed"):
        return -1
    remaining = days_left(task["deadline"])
    if remaining < 0:
        return 100
    if remaining == 0:
        return 90
    if remaining <= 2:
        return 80
    if remaining <= 5:
        return 60
    if remaining <= 10:
        return 40
    return 20

def format_task(task):
    status = "Done" if task.get("completed") else "Pending"
    remaining = days_left(task["deadline"])
    if remaining < 0:
        due_text = f"Overdue by {abs(remaining)} day(s)"
    elif remaining == 0:
        due_text = "Due today"
    else:
        due_text = f"{remaining} day(s) left"
    return (
        f"[{task['id']}] {task['title']} | "
        f"Deadline: {task['deadline']} | {due_text} | "
        f"Priority: {task.get('priority', 'Normal')} | {status}"
    )

def show_menu():
    print("\n" + "=" * 50)
    print("SMART STUDY PLANNER")
    print("=" * 50)
    print("1. Add task")
    print("2. View tasks")
    print("3. Mark task as completed")
    print("4. Delete task")
    print("5. Search task")
    print("6. Show statistics")
    print("7. Exit")

def add_task(tasks):
    print("\nAdd New Task")
    title = input("Task title: ").strip()
    if not title:
        print("Title cannot be empty.")
        return

    deadline = input("Deadline (YYYY-MM-DD): ").strip()
    try:
        parse_date(deadline)
    except ValueError:
        print("Invalid date format. Use YYYY-MM-DD.")
        return

    priority = input("Priority (Low/Normal/High): ").strip().title()
    if priority not in {"Low", "Normal", "High"}:
        priority = "Normal"

    task = {
        "id": next_id(tasks),
        "title": title,
        "deadline": deadline,
        "priority": priority,
        "completed": False,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    tasks.append(task)
    save_tasks(tasks)
    print("Task added successfully.")

def view_tasks(tasks):
    print("\nYour Tasks")
    if not tasks:
        print("No tasks found.")
        return

    sorted_tasks = sorted(tasks, key=lambda t: (t.get("completed", False), -urgency_score(t), t["deadline"]))
    for task in sorted_tasks:
        print(format_task(task))

def mark_completed(tasks):
    print("\nMark Task Completed")
    try:
        task_id = int(input("Enter task ID: "))
    except ValueError:
        print("Invalid ID.")
        return

    for task in tasks:
        if task["id"] == task_id:
            task["completed"] = True
            save_tasks(tasks)
            print("Task marked as completed.")
            return

    print("Task not found.")

def delete_task(tasks):
    print("\nDelete Task")
    try:
        task_id = int(input("Enter task ID: "))
    except ValueError:
        print("Invalid ID.")
        return

    for task in tasks:
        if task["id"] == task_id:
            tasks.remove(task)
            save_tasks(tasks)
            print("Task deleted.")
            return

    print("Task not found.")

def search_task(tasks):
    print("\nSearch Task")
    keyword = input("Enter keyword: ").strip().lower()
    if not keyword:
        print("Keyword cannot be empty.")
        return

    results = [task for task in tasks if keyword in task["title"].lower()]
    if not results:
        print("No matching tasks found.")
        return

    for task in results:
        print(format_task(task))

def show_statistics(tasks):
    total = len(tasks)
    completed = sum(1 for task in tasks if task.get("completed"))
    pending = total - completed
    overdue = sum(1 for task in tasks if not task.get("completed") and days_left(task["deadline"]) < 0)

    print("\nStudy Planner Statistics")
    print(f"Total tasks    : {total}")
    print(f"Completed tasks: {completed}")
    print(f"Pending tasks  : {pending}")
    print(f"Overdue tasks  : {overdue}")

def main():
    tasks = load_tasks()

    while True:
        show_menu()
        choice = input("Choose an option (1-7): ").strip()

        if choice == "1":
            add_task(tasks)
        elif choice == "2":
            view_tasks(tasks)
        elif choice == "3":
            mark_completed(tasks)
        elif choice == "4":
            delete_task(tasks)
        elif choice == "5":
            search_task(tasks)
        elif choice == "6":
            show_statistics(tasks)
        elif choice == "7":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please select 1-7.")

if __name__ == "__main__":
    main()
