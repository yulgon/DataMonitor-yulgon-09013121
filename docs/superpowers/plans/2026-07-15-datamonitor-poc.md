# DataMonitor PoC Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a read-only console admin tool that lists JSON collections under `data/`, lets the user drill into one to see all its records, and re-reads the file on a "새로고침" (refresh) command.

**Architecture:** Two modules — `monitor/reader.py` (pure, read-only file discovery and JSON parsing, no caching) and `monitor/console.py` (a `ConsoleView` I/O wrapper plus a `MonitorConsole` class holding the two-level menu loop: collection list → collection detail). `main.py` wires the two together.

**Tech Stack:** Python 3, pytest (with `tmp_path` fixture for filesystem isolation), stdlib `json`/`os` only.

## Global Constraints

- Read-only — this tool never writes to `data/`.
- No domain-specific entities (`Sample`/`Order`) — records are printed as generic dicts.
- "새로고침" (refresh) means calling `read_collection()` again — no caching layer anywhere.
- A missing/empty `data/` directory is zero collections, not an error — no exceptions for this case.
- Commit messages are written in English.
- Every task ends with its own commit.
- Tests use pytest's `tmp_path` fixture for `reader.py`, and a `FakeView` test double (canned `get_input` responses, recorded `show_message`/`show_menu` calls) for `console.py` — no real `input()`/`print()` in unit tests except where `capsys` is used directly against `ConsoleView`.
- This repo shares no code with `DataPersistence` — `reader.py` is a small, independent read-only implementation, not an import of `JsonRepository`.

---

### Task 1: Project scaffolding + `reader.list_collections()`

**Files:**
- Create: `conftest.py` (repo root, empty — makes `monitor` importable from `tests/`)
- Create: `pytest.ini`
- Create: `monitor/__init__.py` (empty)
- Create: `monitor/reader.py`
- Test: `tests/test_reader.py`

**Interfaces:**
- Produces: `list_collections(base_dir="data") -> list[str]` — sorted collection names (filenames under `base_dir` ending in `.json`, extension stripped)

- [ ] **Step 1: Write the failing test**

Create `tests/test_reader.py`:

```python
from monitor.reader import list_collections


def test_list_collections_returns_sorted_json_filenames_without_extension(tmp_path):
    (tmp_path / "orders.json").write_text("[]", encoding="utf-8")
    (tmp_path / "samples.json").write_text("[]", encoding="utf-8")
    (tmp_path / "notes.txt").write_text("ignore me", encoding="utf-8")

    assert list_collections(str(tmp_path)) == ["orders", "samples"]


def test_list_collections_returns_empty_list_when_dir_missing(tmp_path):
    missing_dir = str(tmp_path / "does_not_exist")
    assert list_collections(missing_dir) == []


def test_list_collections_returns_empty_list_when_dir_empty(tmp_path):
    assert list_collections(str(tmp_path)) == []
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_reader.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'monitor'`

- [ ] **Step 3: Write the scaffolding and minimal implementation**

Create `conftest.py` (repo root) — empty file, zero bytes.

Create `pytest.ini`:

```ini
[pytest]
testpaths = tests
```

Create `monitor/__init__.py` — empty file.

Create `monitor/reader.py`:

```python
import os


def list_collections(base_dir="data"):
    if not os.path.isdir(base_dir):
        return []
    return sorted(
        os.path.splitext(f)[0]
        for f in os.listdir(base_dir)
        if f.endswith(".json")
    )
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_reader.py -v`
Expected: 3 passed

- [ ] **Step 5: Commit**

```bash
git add conftest.py pytest.ini monitor/ tests/test_reader.py
git commit -m "feat: add reader.list_collections()"
```

---

### Task 2: `reader.read_collection()`

**Files:**
- Modify: `monitor/reader.py`
- Modify: `tests/test_reader.py`

**Interfaces:**
- Consumes: nothing new
- Produces: `read_collection(name, base_dir="data") -> list[dict]` — re-reads the file fresh on every call; `[]` if the file doesn't exist

- [ ] **Step 1: Write the failing test**

Append to `tests/test_reader.py`:

```python
import json

from monitor.reader import read_collection


def test_read_collection_returns_parsed_records(tmp_path):
    (tmp_path / "samples.json").write_text(
        json.dumps([{"id": 1, "name": "Sample A"}]), encoding="utf-8"
    )
    assert read_collection("samples", str(tmp_path)) == [{"id": 1, "name": "Sample A"}]


def test_read_collection_returns_empty_list_when_file_missing(tmp_path):
    assert read_collection("missing", str(tmp_path)) == []


def test_read_collection_reflects_file_changes_on_each_call(tmp_path):
    path = tmp_path / "samples.json"
    path.write_text(json.dumps([{"id": 1, "name": "Sample A"}]), encoding="utf-8")
    first = read_collection("samples", str(tmp_path))

    path.write_text(
        json.dumps([{"id": 1, "name": "Sample A"}, {"id": 2, "name": "Sample B"}]),
        encoding="utf-8",
    )
    second = read_collection("samples", str(tmp_path))

    assert first == [{"id": 1, "name": "Sample A"}]
    assert second == [{"id": 1, "name": "Sample A"}, {"id": 2, "name": "Sample B"}]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_reader.py -v`
Expected: FAIL with `ImportError: cannot import name 'read_collection'`

- [ ] **Step 3: Write minimal implementation**

Add to `monitor/reader.py` (add `import json` to the top, alongside `import os`):

```python
def read_collection(name, base_dir="data"):
    path = os.path.join(base_dir, f"{name}.json")
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_reader.py -v`
Expected: 6 passed

- [ ] **Step 5: Commit**

```bash
git add monitor/reader.py tests/test_reader.py
git commit -m "feat: add reader.read_collection()"
```

---

### Task 3: `ConsoleView` + `FakeView` test double

**Files:**
- Create: `monitor/console.py` (with `ConsoleView` only — `MonitorConsole` arrives in Task 4)
- Create: `tests/fakes.py`
- Test: `tests/test_console_view.py`

**Interfaces:**
- Produces: `ConsoleView.show_message(message: str) -> None`
- Produces: `ConsoleView.show_menu(title: str, options: list[tuple[int, str]]) -> None`
- Produces: `ConsoleView.get_input(prompt: str) -> str`
- Produces: `FakeView(inputs: list[str] = None)` with `.messages: list[str]`, `.menus: list[tuple]`, same method signatures as `ConsoleView`, `get_input` pops from `inputs` in order.

- [ ] **Step 1: Write the failing test**

Create `tests/test_console_view.py`:

```python
from monitor.console import ConsoleView


def test_show_menu_prints_title_and_numbered_options(capsys):
    view = ConsoleView()
    view.show_menu("컬렉션 목록", [(1, "samples"), (2, "종료")])
    captured = capsys.readouterr()
    assert "컬렉션 목록" in captured.out
    assert "1. samples" in captured.out
    assert "2. 종료" in captured.out


def test_show_message_prints_the_message(capsys):
    view = ConsoleView()
    view.show_message("hello")
    captured = capsys.readouterr()
    assert "hello" in captured.out
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_console_view.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'monitor.console'`

- [ ] **Step 3: Write minimal implementation**

Create `monitor/console.py`:

```python
class ConsoleView:
    def show_message(self, message):
        print(message)

    def show_menu(self, title, options):
        print(f"\n=== {title} ===")
        for number, label in options:
            print(f"{number}. {label}")

    def get_input(self, prompt):
        return input(prompt)
```

Create `tests/fakes.py` (not itself a test file — a shared test double used by Task 4):

```python
class FakeView:
    """Test double for ConsoleView: feeds canned inputs, records shown output."""

    def __init__(self, inputs=None):
        self._inputs = list(inputs or [])
        self.messages = []
        self.menus = []

    def show_message(self, message):
        self.messages.append(message)

    def show_menu(self, title, options):
        self.menus.append((title, options))

    def get_input(self, prompt):
        return self._inputs.pop(0)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_console_view.py -v`
Expected: 2 passed

- [ ] **Step 5: Commit**

```bash
git add monitor/console.py tests/fakes.py tests/test_console_view.py
git commit -m "feat: add ConsoleView and FakeView test double"
```

---

### Task 4: `MonitorConsole` (collection list + detail view)

**Files:**
- Modify: `monitor/console.py` (add `MonitorConsole`, importing from `monitor.reader`)
- Test: `tests/test_monitor_console.py`

**Interfaces:**
- Consumes: `FakeView` from `tests/fakes.py`; `list_collections`, `read_collection` from `monitor/reader.py`
- Produces: `MonitorConsole(view, base_dir="data")` with `.run() -> None`

- [ ] **Step 1: Write the failing test**

Create `tests/test_monitor_console.py`:

```python
import json

from monitor.console import MonitorConsole
from tests.fakes import FakeView


def _write_json(tmp_path, name, data):
    (tmp_path / f"{name}.json").write_text(json.dumps(data), encoding="utf-8")


def test_run_shows_no_data_message_when_no_collections_exist(tmp_path):
    view = FakeView(inputs=[])
    console = MonitorConsole(view, base_dir=str(tmp_path))
    console.run()
    assert "조회할 데이터가 없습니다." in view.messages


def test_run_lists_collections_with_exit_as_last_option(tmp_path):
    _write_json(tmp_path, "samples", [])
    view = FakeView(inputs=["2"])  # samples=1, exit=2
    console = MonitorConsole(view, base_dir=str(tmp_path))
    console.run()
    assert view.menus[0][1] == [(1, "samples"), (2, "종료")]


def test_selecting_a_collection_shows_its_records(tmp_path):
    _write_json(tmp_path, "samples", [{"id": 1, "name": "Sample A"}])
    view = FakeView(inputs=["1", "2", "2"])  # select samples, back, exit
    console = MonitorConsole(view, base_dir=str(tmp_path))
    console.run()
    assert any("Sample A" in m for m in view.messages)


def test_refresh_rereads_the_file(tmp_path):
    _write_json(tmp_path, "samples", [{"id": 1, "name": "Sample A"}])
    view = FakeView(inputs=["1", "1", "2", "2"])  # select, refresh, back, exit
    console = MonitorConsole(view, base_dir=str(tmp_path))
    console.run()
    occurrences = sum(1 for m in view.messages if "Sample A" in m)
    assert occurrences >= 2


def test_invalid_choice_in_main_menu_reprompts(tmp_path):
    _write_json(tmp_path, "samples", [])
    view = FakeView(inputs=["9", "2"])  # invalid, then exit
    console = MonitorConsole(view, base_dir=str(tmp_path))
    console.run()
    assert "잘못된 입력입니다." in view.messages


def test_invalid_choice_in_detail_view_reprompts(tmp_path):
    _write_json(tmp_path, "samples", [])
    view = FakeView(inputs=["1", "9", "2", "2"])  # select, invalid, back, exit
    console = MonitorConsole(view, base_dir=str(tmp_path))
    console.run()
    assert "잘못된 입력입니다." in view.messages
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_monitor_console.py -v`
Expected: FAIL with `ImportError: cannot import name 'MonitorConsole'`

- [ ] **Step 3: Write minimal implementation**

Add to `monitor/console.py` (add `from monitor.reader import list_collections, read_collection` to the top, alongside the existing `ConsoleView` class):

```python
class MonitorConsole:
    def __init__(self, view, base_dir="data"):
        self.view = view
        self.base_dir = base_dir

    def run(self):
        while True:
            collections = list_collections(self.base_dir)
            if not collections:
                self.view.show_message("조회할 데이터가 없습니다.")
                return

            exit_number = len(collections) + 1
            options = [(i + 1, name) for i, name in enumerate(collections)]
            options.append((exit_number, "종료"))
            self.view.show_menu("컬렉션 목록", options)
            choice = self.view.get_input("번호를 선택하세요: ")

            if choice == str(exit_number):
                return

            index = self._parse_choice(choice, len(collections))
            if index is None:
                self.view.show_message("잘못된 입력입니다.")
                continue

            self._show_detail(collections[index])

    def _parse_choice(self, choice, count):
        try:
            number = int(choice)
        except ValueError:
            return None
        if number < 1 or number > count:
            return None
        return number - 1

    def _show_detail(self, name):
        while True:
            records = read_collection(name, self.base_dir)
            self.view.show_message(f"[{name}] {len(records)}건")
            for record in records:
                self.view.show_message(str(record))

            self.view.show_menu(f"컬렉션: {name}", [(1, "새로고침"), (2, "뒤로가기")])
            choice = self.view.get_input("번호를 선택하세요: ")

            if choice == "1":
                continue
            elif choice == "2":
                return
            else:
                self.view.show_message("잘못된 입력입니다.")
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_monitor_console.py -v`
Expected: 6 passed

- [ ] **Step 5: Commit**

```bash
git add monitor/console.py tests/test_monitor_console.py
git commit -m "feat: add MonitorConsole with collection list and detail view"
```

---

### Task 5: `main.py` wiring + full test suite + manual smoke test

**Files:**
- Create: `main.py`
- Create: `.gitignore`

**Interfaces:**
- Consumes: `ConsoleView`, `MonitorConsole` from `monitor/console.py`
- Produces: `main()` entry point run via `if __name__ == "__main__"`

- [ ] **Step 1: Write main.py and .gitignore**

Create `main.py`:

```python
from monitor.console import ConsoleView, MonitorConsole


def main():
    view = ConsoleView()
    console = MonitorConsole(view)
    console.run()


if __name__ == "__main__":
    main()
```

Create `.gitignore`:

```
__pycache__/
*.pyc
.pytest_cache/
data/
```

- [ ] **Step 2: Run the full automated test suite**

Run: `pytest -v`
Expected: all tests from Tasks 1-4 pass (17 passed)

- [ ] **Step 3: Manual smoke test — walk the full menu flow**

Create a throwaway local data file to view (this repo's own `./data`, gitignored):

```bash
mkdir -p data
printf '[{"id": 1, "name": "Sample A"}]' > data/samples.json
```

Run:

```bash
printf "1\n1\n2\n2\n" | python main.py
```

(inputs: select collection 1 (samples) → refresh → back to list → exit)

Expected: prints the collection list (`1. samples`, `2. 종료`), then the record `{'id': 1, 'name': 'Sample A'}` twice (once on initial view, once after refresh), then returns to the list and exits cleanly — no tracebacks.

Clean up the throwaway file afterward (it's gitignored, but remove it so the repo's working directory doesn't carry stray local state):

```bash
rm -rf data
```

- [ ] **Step 4: Commit**

```bash
git add main.py .gitignore
git commit -m "feat: wire up main.py entry point for DataMonitor PoC"
```

## Self-Review Notes

- **Spec coverage:** collection discovery, "no data" message, numbered selection with exit as the last option, full record printing, refresh (re-read), back-to-list, and invalid-input handling in both menu levels are all covered by a task and a test.
- **Placeholder scan:** no TBD/TODO; every step has complete, runnable code.
- **Type consistency:** `MonitorConsole(view, base_dir="data")`'s constructor and `list_collections`/`read_collection`'s signatures are used identically across Tasks 4-5; `FakeView`'s method names (`show_message`, `show_menu`, `get_input`) match `ConsoleView`'s exactly, as established in Task 3 and relied on unchanged in Task 4.
