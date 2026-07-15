import json

from monitor.reader import list_collections, read_collection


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


def test_read_collection_returns_parsed_records(tmp_path):
    (tmp_path / "samples.json").write_text(
        json.dumps([{"id": 1, "name": "Sample A"}]), encoding="utf-8"
    )
    assert read_collection("samples", str(tmp_path)) == [{"id": 1, "name": "Sample A"}]


def test_read_collection_returns_empty_list_when_file_missing(tmp_path):
    assert read_collection("missing", str(tmp_path)) == []


def test_list_collections_ignores_directories_named_like_json_files(tmp_path):
    (tmp_path / "weird.json").mkdir()
    (tmp_path / "orders.json").write_text("[]", encoding="utf-8")

    assert list_collections(str(tmp_path)) == ["orders"]


def test_read_collection_returns_empty_list_when_path_is_directory(tmp_path):
    (tmp_path / "weird.json").mkdir()

    assert read_collection("weird", str(tmp_path)) == []


def test_read_collection_returns_empty_list_on_malformed_json(tmp_path):
    (tmp_path / "broken.json").write_text("{not valid json", encoding="utf-8")

    assert read_collection("broken", str(tmp_path)) == []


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
