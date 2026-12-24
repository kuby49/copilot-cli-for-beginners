import sys
from pathlib import Path

APP_PATH = Path(__file__).resolve().parents[1] / "streamlit_app.py"
sys.path.insert(0, str(APP_PATH.parent))

import books
import pytest
from books import BookCollection
from streamlit.testing.v1 import AppTest


@pytest.fixture(autouse=True)
def use_temp_data_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    temp_file = tmp_path / "data.json"
    temp_file.write_text("[]", encoding="utf-8")
    monkeypatch.setattr(books, "DATA_FILE", str(temp_file))


def run_app() -> AppTest:
    return AppTest.from_file(str(APP_PATH)).run()


def test_add_mark_read_and_remove_book() -> None:
    app = run_app()
    app.text_input(key="add_title").set_value("Dune")
    app.text_input(key="add_author").set_value("Frank Herbert")
    app.number_input(key="add_year").set_value(1965)
    app.button(key="add_book_submit").click().run()

    assert any("Book added successfully." in item.value for item in app.success)
    assert any("Dune by Frank Herbert (1965) - Unread" == item.value for item in app.text)

    app.selectbox(key="mark_title").select("Dune")
    app.button(key="mark_read_submit").click().run()

    assert any('"Dune" marked as read.' in item.value for item in app.success)
    assert any("Dune by Frank Herbert (1965) - Read" == item.value for item in app.text)

    app.selectbox(key="remove_title").select("Dune")
    app.button(key="remove_book_submit").click().run()

    assert any('"Dune" removed.' in item.value for item in app.success)
    assert not any("Dune by Frank Herbert" in item.value for item in app.text)


def test_search_and_read_status_filter() -> None:
    collection = BookCollection()
    collection.add_book("Dune", "Frank Herbert", 1965)
    collection.add_book("The Hobbit", "J.R.R. Tolkien", 1937)
    collection.mark_as_read("The Hobbit")

    app = run_app()
    app.text_input(key="search_query").set_value("TOLKIEN")
    app.selectbox(key="read_status_filter").select("Read").run()

    visible_books = [item.value for item in app.text]
    assert any(
        "The Hobbit by J.R.R. Tolkien (1937) - Read" in item
        for item in visible_books
    )
    assert not any("Dune by Frank Herbert" in item for item in visible_books)

    app.text_input(key="search_query").set_value("unknown title")
    app.selectbox(key="read_status_filter").select("All").run()

    assert any(
        "No books match your search and filter." in item.value for item in app.info
    )


def test_empty_collection_and_invalid_add_show_feedback() -> None:
    app = run_app()
    assert any("Your collection is empty." in item.value for item in app.info)

    app.text_input(key="add_author").set_value("Frank Herbert")
    app.button(key="add_book_submit").click().run()

    assert any("Title and author are required." in item.value for item in app.error)
