import streamlit as st

from books import Book, BookCollection


def show_books(books: list[Book]) -> None:
    if not books:
        st.info("No books match your search and filter.")
        return

    for book in books:
        status = "Read" if book.read else "Unread"
        st.text(f"{book.title} by {book.author} ({book.year}) - {status}")


def main() -> None:
    st.set_page_config(page_title="Book Collection", page_icon="📚")
    st.title("Book Collection")

    collection = BookCollection()

    st.subheader("Add a book")
    with st.form("add_book_form"):
        title = st.text_input("Title", key="add_title")
        author = st.text_input("Author", key="add_author")
        year = st.number_input(
            "Year", min_value=0, max_value=9999, value=0, step=1, key="add_year"
        )
        submitted = st.form_submit_button("Add book", key="add_book_submit")

    if submitted:
        if not title.strip() or not author.strip():
            st.error("Title and author are required.")
        else:
            collection.add_book(title.strip(), author.strip(), int(year))
            st.success("Book added successfully.")

    books = collection.list_books()
    if books:
        st.subheader("Manage books")
        mark_column, remove_column = st.columns(2)

        with mark_column:
            with st.form("mark_read_form"):
                mark_title = st.selectbox(
                    "Book to mark as read",
                    options=[book.title for book in books],
                    key="mark_title",
                )
                mark_submitted = st.form_submit_button(
                    "Mark as read", key="mark_read_submit"
                )

            if mark_submitted:
                if collection.mark_as_read(mark_title):
                    st.success(f'"{mark_title}" marked as read.')
                else:
                    st.error(f'Could not find "{mark_title}".')

        with remove_column:
            with st.form("remove_book_form"):
                remove_title = st.selectbox(
                    "Book to remove",
                    options=[book.title for book in books],
                    key="remove_title",
                )
                remove_submitted = st.form_submit_button(
                    "Remove book", key="remove_book_submit"
                )

            if remove_submitted:
                if collection.remove_book(remove_title):
                    st.success(f'"{remove_title}" removed.')
                else:
                    st.error(f'Could not find "{remove_title}".')
    else:
        st.info("Your collection is empty. Add a book to get started.")

    st.subheader("Your books")
    query = st.text_input("Search title or author", key="search_query")
    status_label = st.selectbox(
        "Read status",
        options=["All", "Unread", "Read"],
        key="read_status_filter",
    )
    read_status = {"All": None, "Unread": False, "Read": True}[status_label]
    show_books(collection.search_books(query, read_status))


main()
