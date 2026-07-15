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
