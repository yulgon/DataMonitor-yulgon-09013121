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
