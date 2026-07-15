# DataMonitor PoC — Design

## Context

This is stage 3 of the 5-stage S-Semi curriculum
(ConsoleMVC → DataPersistence → DataMonitor → DummyDataGenerator →
SampleOrderSystem) building toward `SampleOrderSystem`, a console-based
sample ("시료") order/production management program (see workspace
`description.md` for the full domain). Stage 2 (`DataPersistence`) built a
generic `JsonRepository` (one JSON file per collection under `data/`). Stage
3 (`DataMonitor`) is a separate git repo with no code sharing from
`DataPersistence`, so it re-implements its own small, read-only JSON reading
logic rather than importing `JsonRepository`. `DataMonitor` is an admin tool
for viewing whatever is currently stored on disk, refreshed on demand — it
never writes.

## Scope

**In scope:** discovering `*.json` files under this repo's own `data/`
directory, letting the user pick one by number, printing its full record
list, and re-reading the same file on a "refresh" command so the view always
reflects current disk contents.

**Out of scope:** writing/editing data (read-only tool), auto-refreshing on
a timer (refresh is user-triggered via a menu command), record counts/summary
view (explicitly not requested), domain-specific entities (`Sample`/`Order`
— this stage only knows about generic JSON collections), and pointing at a
different repo's `data/` directory (this PoC reads its own `./data`; wiring
to `SampleOrderSystem`'s real data path happens in stage 5).

## Package Structure

```
DataMonitor-yulgon-09013121/
  main.py                # entry point
  monitor/
    __init__.py
    reader.py             # list_collections(base_dir), read_collection(name, base_dir) — read-only
    console.py            # menu loop: collection list -> pick by number -> detail view -> refresh/back/exit
```

`data/` is this repo's own subdirectory, used for independent PoC testing
(the next curriculum stage, `DummyDataGenerator`, is what will populate it
with real test data; `SampleOrderSystem` wires this mechanism to the real
data path).

## Menu Flow

```
Main: scan data/ for *.json files, show as a numbered list (e.g. 1. samples  2. orders)
  -> selecting a number enters that collection's detail view:
     - prints every record in the collection
     - "새로고침" (refresh) re-reads the file and reprints
     - "뒤로가기" (back) returns to the collection list
  -> exit
```

If no `*.json` files exist under `data/`, show a "조회할 데이터가 없습니다"
message instead of a list.

## Data Flow

`reader.list_collections(base_dir)` returns a sorted list of collection
names (filenames under `base_dir` matching `*.json`, extension stripped).
`reader.read_collection(name, base_dir)` reads that JSON file fresh on every
call — no caching, since "refresh" is defined as calling this function
again, and no-caching keeps that guarantee trivially true.

## Error Handling

A missing or empty `data/` directory is treated as zero collections (no
exception) — the console shows the "no data to view" message. An invalid
menu choice re-prompts, same convention as `ConsoleMVC`.

## Testing

`reader.py`'s functions are tested against real file I/O using pytest's
`tmp_path` fixture: collection discovery, JSON parsing of a populated file,
and the empty-directory case. `console.py`'s menu flow is tested the same
way `ConsoleMVC`'s controllers were — a fake view/input object records what
was shown and feeds canned menu choices, so no real `print`/`input` runs
during tests.

## Process Note

Implementation proceeds step-by-step; each step ends with its own git
commit, in English (same convention as `ConsoleMVC` and `DataPersistence`).
