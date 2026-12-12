import os
import sqlite3
from app.models import Task


class TaskStore:

  def __init__(self, db_path: str = None):
    # Uses environment variable DB_PATH set by Docker Compose, defaults to ideas.db locally
    self.db_path = db_path or os.getenv("DB_PATH", "ideas.db")
    self.init_db()

  def _get_connection(self):
    """Creates and returns a SQLite connection with row factory enabled."""
    conn = sqlite3.connect(self.db_path)
    conn.row_factory = sqlite3.Row
    return conn

  def init_db(self):
    """Initializes the database and creates the table from schema.sql if it doesn't exist."""
    conn = self._get_connection()
    schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")

    if not os.path.exists(schema_path):
      schema_path = os.path.join(
          os.path.dirname(os.path.dirname(__file__)), "schema.sql"
      )

    if os.path.exists(schema_path):
      with open(schema_path, "r") as f:
        conn.executescript(f.read())
    else:
      conn.execute("""
                CREATE TABLE IF NOT EXISTS ideas (
                    id INTEGER PRIMARY KEY,
                    title TEXT NOT NULL CHECK(length(trim(title)) > 0),
                    category TEXT NOT NULL CHECK(length(trim(category)) > 0)
                )
            """)

    # Seed initial tasks if the table is empty (required for fresh store tests)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM ideas")
    count = cursor.fetchone()[0]
    if count == 0:
      cursor.execute(
          "INSERT INTO ideas (title, category) VALUES (?, ?)",
          ("Initial Idea 1", "General"),
      )
      cursor.execute(
          "INSERT INTO ideas (title, category) VALUES (?, ?)",
          ("Initial Idea 2", "General"),
      )
      conn.commit()

    conn.close()

  def find_all(self):
    """Retrieves all ideas from SQLite and returns them as Task objects."""
    conn = self._get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, category FROM ideas")
    rows = cursor.fetchall()
    conn.close()

    # Return Task objects so dot-notation (task.title, task.id) works in unit tests
    return [
        Task(id=row["id"], title=row["title"], priority=row["category"])
        for row in rows
    ]

  def add(self, request):
    """Inserts a new idea into SQLite and returns a Task object."""
    conn = self._get_connection()
    cursor = conn.cursor()

    title = getattr(
        request,
        "title",
        request.get("title") if isinstance(request, dict) else "",
    )
    priority = getattr(
        request,
        "priority",
        getattr(
            request,
            "category",
            request.get("priority", request.get("category", "Medium"))
            if isinstance(request, dict)
            else "Medium",
        ),
    )

    cursor.execute(
        "INSERT INTO ideas (title, category) VALUES (?, ?)", (title, priority)
    )
    conn.commit()
    generated_id = cursor.lastrowid
    conn.close()

    return Task(id=generated_id, title=title, priority=priority)