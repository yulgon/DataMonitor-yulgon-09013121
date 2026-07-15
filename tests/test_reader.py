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
