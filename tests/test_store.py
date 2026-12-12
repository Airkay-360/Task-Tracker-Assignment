from app.store import TaskStore


def test_fresh_store_contains_seed_tasks(tmp_path):
  db_file = tmp_path / "test.db"
  store = TaskStore(db_path=str(db_file))
  tasks = store.find_all()
  assert len(tasks) == 2


def test_adding_task_stores_title_and_priority(tmp_path):
  db_file = tmp_path / "test.db"
  store = TaskStore(db_path=str(db_file))
  new_task = {"title": "Learn Docker", "priority": "High"}
  added = store.add(new_task)
  assert added.title == "Learn Docker"
  assert added.priority == "High"


def test_two_new_tasks_receive_different_ids(tmp_path):
  db_file = tmp_path / "test.db"
  store = TaskStore(db_path=str(db_file))
  t1 = store.add({"title": "Task A", "priority": "Low"})
  t2 = store.add({"title": "Task B", "priority": "High"})
  assert t1.id != t2.id


def test_persistence(tmp_path):
  """Required Step 5 persistence test."""
  db_file = tmp_path / "test.db"

  # 1. Create a record using store instance 1
  store1 = TaskStore(db_path=str(db_file))
  added = store1.add({"title": "Persistent Idea", "priority": "Urgent"})

  # 2. Reopen the store using the same temporary database file
  store2 = TaskStore(db_path=str(db_file))
  tasks = store2.find_all()

  # 3. Confirm that the same id, title, and category remain available
  found = [t for t in tasks if t.id == added.id]
  assert len(found) == 1
  assert found[0].title == "Persistent Idea"
  assert found[0].priority == "Urgent"