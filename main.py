
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from pathlib import Path
from datetime import date

# Database setup
db_path = Path(__file__).with_name("tasks.db")
conn = sqlite3.connect(db_path)

conn.execute("""
    CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        due_date TEXT,
        completed INTEGER DEFAULT 0
    )
""")
conn.commit()

# Main window
root = tk.Tk()
root.title("Smart Task Manager")
root.geometry("850x750")
root.minsize(720, 550)
root.configure(bg="#0f172a")

BG = "#0f172a"
CARD = "#1e293b"
WHITE = "#f8fafc"
BLUE = "#2563eb"
GREEN = "#16a34a"
RED = "#dc2626"

task_var = tk.StringVar()
date_var = tk.StringVar()
search_var = tk.StringVar()
stats_var = tk.StringVar()


# Load tasks from database
def load_tasks(*args):
    for item in tree.get_children():
        tree.delete(item)

    keyword = "%" + search_var.get() + "%"

    rows = conn.execute("""
        SELECT id, title, due_date, completed
        FROM tasks
        WHERE title LIKE ?
        ORDER BY completed, id DESC
    """, (keyword,)).fetchall()

    for task_id, title, due, completed in rows:
        status = "Completed" if completed else "Pending"

        tree.insert(
            "", "end",
            iid=str(task_id),
            values=(title, due, status),
            tags=("done" if completed else "pending",)
        )

    total, completed = conn.execute("""
        SELECT COUNT(*), COALESCE(SUM(completed), 0)
        FROM tasks
    """).fetchone()

    pending = total - completed

    stats_var.set(
        f"Total: {total}     Completed: {completed}"
        f"     Pending: {pending}"
    )

    percent = completed / total * 100 if total else 0
    progress["value"] = percent
    progress_label.config(text=f"Progress: {percent:.0f}%")


# Validate user input
def get_input():
    title = task_var.get().strip()
    due = date_var.get().strip()

    if not title:
        messagebox.showwarning("Warning", "Enter a task!")
        return None

    if due:
        try:
            date.fromisoformat(due)
        except ValueError:
            messagebox.showwarning(
                "Invalid Date",
                "Use YYYY-MM-DD format."
            )
            return None

    return title, due


# Add task
def add_task():
    values = get_input()
    if values is None:
        return

    conn.execute(
        "INSERT INTO tasks (title, due_date) VALUES (?, ?)",
        values
    )
    conn.commit()

    task_var.set("")
    date_var.set("")
    load_tasks()


# Get selected task
def selected_id():
    selected = tree.selection()

    if not selected:
        messagebox.showwarning(
            "Warning", "Please select a task."
        )
        return None

    return int(selected[0])


# Complete or reopen task
def complete_task():
    task_id = selected_id()

    if task_id is not None:
        conn.execute("""
            UPDATE tasks
            SET completed = 1 - completed
            WHERE id = ?
        """, (task_id,))

        conn.commit()
        load_tasks()


# Edit task
def edit_task():
    task_id = selected_id()
    if task_id is None:
        return

    values = get_input()
    if values is None:
        return

    conn.execute("""
        UPDATE tasks
        SET title = ?, due_date = ?
        WHERE id = ?
    """, (*values, task_id))

    conn.commit()
    task_var.set("")
    date_var.set("")
    load_tasks()


# Delete task
def delete_task():
    task_id = selected_id()

    if task_id is not None:
        answer = messagebox.askyesno(
            "Confirm Delete",
            "Do you want to delete this task?"
        )

        if answer:
            conn.execute(
                "DELETE FROM tasks WHERE id = ?",
                (task_id,)
            )
            conn.commit()
            task_var.set("")
            date_var.set("")
            load_tasks()


# Display selected task in input fields
def select_task(event):
    selected = tree.selection()

    if selected:
        values = tree.item(selected[0], "values")
        task_var.set(values[0])
        date_var.set(values[1])


# Button design
def create_button(parent, text, color, command):
    return tk.Button(
        parent,
        text=text,
        bg=color,
        fg=WHITE,
        activebackground=color,
        activeforeground=WHITE,
        font=("Segoe UI", 10, "bold"),
        relief="flat",
        cursor="hand2",
        padx=15,
        pady=9,
        command=command
    )


# Application heading
tk.Label(
    root,
    text="SMART TASK MANAGER",
    font=("Segoe UI", 25, "bold"),
    bg=BG,
    fg=WHITE
).pack(pady=(20, 5))

tk.Label(
    root,
    text="Organize your tasks. Manage your time.",
    font=("Segoe UI", 11),
    bg=BG,
    fg="#94a3b8"
).pack()


# Statistics panel
tk.Label(
    root,
    textvariable=stats_var,
    font=("Segoe UI", 14, "bold"),
    bg=CARD,
    fg=WHITE,
    pady=15
).pack(fill="x", padx=25, pady=15)


# Input panel
input_frame = tk.Frame(root, bg=CARD, padx=15, pady=12)
input_frame.pack(fill="x", padx=25)

tk.Label(
    input_frame, text="Task Name",
    bg=CARD, fg=WHITE
).grid(row=0, column=0, sticky="w")

tk.Label(
    input_frame, text="Due Date (YYYY-MM-DD)",
    bg=CARD, fg=WHITE
).grid(row=0, column=1, sticky="w")

task_entry = tk.Entry(
    input_frame,
    textvariable=task_var,
    font=("Segoe UI", 12),
    bg="#334155",
    fg=WHITE,
    insertbackground=WHITE,
    relief="flat"
)
task_entry.grid(
    row=1, column=0,
    sticky="ew", padx=(0, 10), ipady=8
)

tk.Entry(
    input_frame,
    textvariable=date_var,
    font=("Segoe UI", 12),
    bg="#334155",
    fg=WHITE,
    insertbackground=WHITE,
    relief="flat",
    width=18
).grid(row=1, column=1, ipady=8)

create_button(
    input_frame, "+ Add Task", BLUE, add_task
).grid(row=1, column=2, padx=10)

input_frame.columnconfigure(0, weight=1)


# Search panel
search_frame = tk.Frame(root, bg=BG)
search_frame.pack(fill="x", padx=25, pady=15)

tk.Label(
    search_frame,
    text="Search:",
    bg=BG,
    fg=WHITE
).pack(side="left")

tk.Entry(
    search_frame,
    textvariable=search_var,
    font=("Segoe UI", 11),
    bg=CARD,
    fg=WHITE,
    insertbackground=WHITE,
    relief="flat"
).pack(side="left", fill="x", expand=True, padx=10, ipady=7)


# Task table styling
style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Treeview",
    background=CARD,
    foreground=WHITE,
    fieldbackground=CARD,
    rowheight=34,
    font=("Segoe UI", 11),
    borderwidth=0
)

style.configure(
    "Treeview.Heading",
    background="#334155",
    foreground=WHITE,
    font=("Segoe UI", 10, "bold")
)

style.map(
    "Treeview",
    background=[("selected", BLUE)]
)

style.configure(
    "Horizontal.TProgressbar",
    background=GREEN,
    troughcolor=CARD
)

tree = ttk.Treeview(
    root,
    columns=("task", "date", "status"),
    show="headings",
    selectmode="browse"
)

tree.heading("task", text="Task Name")
tree.heading("date", text="Due Date")
tree.heading("status", text="Status")

tree.column("task", width=400)
tree.column("date", width=130, anchor="center")
tree.column("status", width=120, anchor="center")

tree.tag_configure("done", foreground="#4ade80")
tree.tag_configure("pending", foreground="#fbbf24")

tree.configure(height=5)
tree.pack(fill="both", expand=True, padx=25)
tree.bind("<<TreeviewSelect>>", select_task)


# Action buttons
button_frame = tk.Frame(root, bg=BG)
button_frame.pack(pady=15)

create_button(
    button_frame, "Complete / Reopen",
    GREEN, complete_task
).pack(side="left", padx=5)

create_button(
    button_frame, "Edit Task",
    BLUE, edit_task
).pack(side="left", padx=5)

create_button(
    button_frame, "Delete Task",
    RED, delete_task
).pack(side="left", padx=5)


# Completion progress
progress_label = tk.Label(
    root,
    text="Progress: 0%",
    bg=BG,
    fg=WHITE
)
progress_label.pack()

progress = ttk.Progressbar(
    root,
    maximum=100,
    mode="determinate"
)
progress.pack(fill="x", padx=25, pady=8)

tk.Label(
    root,
    text="Powered by Python & SQLite | Version 1.0",
    bg=BG,
    fg="#64748b"
).pack(pady=8)


# Start application
def close_app():
    conn.close()
    root.destroy()


root.protocol("WM_DELETE_WINDOW", close_app)
search_var.trace_add("write", load_tasks)

load_tasks()
task_entry.focus()
root.mainloop()
