
import customtkinter as ctk
from tkinter import ttk, messagebox

from database.book_service import add_book, get_all_books


# =========================================================
# LIBRARYPRO - COMPACT BOOK MANAGEMENT UI
# =========================================================

WHITE = "#FFFFFF"
NAVY = "#172554"
BLUE = "#2563EB"
BLUE_HOVER = "#1D4ED8"
TEXT = "#172033"
MUTED = "#64748B"
BORDER = "#E2E8F0"
LIGHT_BLUE = "#EFF6FF"
GREEN = "#0F766E"


class BooksPage(ctk.CTkFrame):

    def __init__(self, parent, admin_id):
        super().__init__(parent, fg_color="transparent")
        self.admin_id = admin_id
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        # =================================================
        # INVENTORY SUMMARY - COMPACT
        # =================================================

        summary = ctk.CTkFrame(
            self,
            fg_color=NAVY,
            corner_radius=12,
            height=65
        )
        summary.grid(
            row=0, column=0,
            sticky="ew",
            pady=(0, 5)
        )
        summary.grid_columnconfigure(0, weight=1)
        summary.grid_propagate(False)

        summary_left = ctk.CTkFrame(
            summary,
            fg_color="transparent"
        )
        summary_left.pack(
            side="left",
            fill="y",
            padx=14,
            pady=5
        )

        ctk.CTkLabel(
            summary_left,
            text="YOUR LIBRARY COLLECTION",
            font=("Segoe UI", 9, "bold"),
            text_color="#A9C5FF"
        ).pack(anchor="w")

        ctk.CTkLabel(
            summary_left,
            text="Every book, organized in one place.",
            font=("Segoe UI", 12, "bold"),
            text_color=WHITE
        ).pack(anchor="w", pady=(2, 0))

        summary_right = ctk.CTkFrame(
            summary,
            fg_color="#263A60",
            corner_radius=9
        )
        summary_right.pack(
            side="right",
            padx=12,
            pady=4
        )

        ctk.CTkLabel(
            summary_right,
            text="TOTAL TITLES",
            font=("Segoe UI", 8, "bold"),
            text_color="#B9CBEA"
        ).pack(padx=10, pady=(3, 0))

        self.book_count = ctk.CTkLabel(
            summary_right,
            text="0",
            font=("Segoe UI", 17, "bold"),
            text_color=WHITE
        )
        self.book_count.pack(padx=10, pady=(0, 3))

        # =================================================
        # ADD BOOK FORM - REDUCED HEIGHT
        # =================================================

        form = ctk.CTkFrame(
            self,
            fg_color=WHITE,
            corner_radius=12,
            border_width=1,
            border_color=BORDER
        )
        form.grid(
            row=1, column=0,
            sticky="ew",
            pady=(0, 5)
        )

        form.grid_columnconfigure(
            (0, 1, 2),
            weight=1,
            uniform="book_fields"
        )

        form_heading = ctk.CTkFrame(
            form,
            fg_color="transparent"
        )
        form_heading.grid(
            row=0, column=0,
            columnspan=3,
            sticky="ew",
            padx=14,
            pady=(8, 2)
        )

        ctk.CTkLabel(
            form_heading,
            text="＋  Add a New Book",
            font=("Segoe UI", 15, "bold"),
            text_color=TEXT
        ).pack(anchor="w")

        ctk.CTkLabel(
            form_heading,
            text="Enter the book details below to add it to your collection.",
            font=("Segoe UI", 10),
            text_color=MUTED
        ).pack(anchor="w", pady=(1, 0))

        self.isbn = self.make_entry(form, "ISBN", 1, 0)
        self.title_entry = self.make_entry(form, "Book Title", 1, 1)
        self.author = self.make_entry(form, "Author", 1, 2)

        self.category = self.make_entry(form, "Category", 2, 0)
        self.publisher = self.make_entry(form, "Publisher", 2, 1)
        self.year = self.make_entry(form, "Published Year", 2, 2)

        self.copies = self.make_entry(form, "Total Copies", 3, 0)

        ctk.CTkLabel(
            form,
            text="* Title, author and copies are required",
            font=("Segoe UI", 9),
            text_color=MUTED
        ).grid(
            row=3, column=1,
            sticky="w",
            padx=8,
            pady=(9, 9)
        )

        ctk.CTkButton(
            form,
            text="＋   Add Book",
            height=36,
            corner_radius=8,
            font=("Segoe UI", 12, "bold"),
            fg_color=BLUE,
            hover_color=BLUE_HOVER,
            text_color=WHITE,
            command=self.save_book
        ).grid(
            row=3, column=2,
            sticky="ew",
            padx=(6, 14),
            pady=(5, 9)
        )

        # =================================================
        # SEARCH BAR - COMPACT
        # =================================================

        search_row = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        search_row.grid(
            row=2, column=0,
            sticky="ew",
            pady=(0, 5)
        )

        search_row.grid_columnconfigure(0, weight=1)

        search_box = ctk.CTkFrame(
            search_row,
            fg_color=WHITE,
            corner_radius=9,
            border_width=1,
            border_color=BORDER
        )
        search_box.grid(
            row=0, column=0,
            sticky="ew"
        )
        search_box.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            search_box,
            text="⌕",
            font=("Segoe UI", 21),
            text_color=BLUE
        ).grid(
            row=0, column=0,
            padx=(10, 4),
            pady=1
        )

        self.search = ctk.CTkEntry(
            search_box,
            placeholder_text="Search by title, author, ISBN or category...",
            height=32,
            corner_radius=7,
            border_width=0,
            fg_color=WHITE,
            text_color=TEXT,
            placeholder_text_color="#94A3B8",
            font=("Segoe UI", 11)
        )
        self.search.grid(
            row=0, column=1,
            sticky="ew",
            padx=(0, 7),
            pady=1
        )
        self.search.bind(
            "<KeyRelease>",
            lambda event: self.refresh_books()
        )

        ctk.CTkButton(
            search_row,
            text="Refresh",
            width=88,
            height=34,
            corner_radius=8,
            fg_color=LIGHT_BLUE,
            hover_color="#DBEAFE",
            text_color=BLUE,
            font=("Segoe UI", 11, "bold"),
            command=self.refresh_books
        ).grid(
            row=0, column=1,
            padx=(10, 0)
        )

        # =================================================
        # BOOK INVENTORY - MORE VISIBLE SPACE
        # =================================================

        table_frame = ctk.CTkFrame(
            self,
            fg_color=WHITE,
            corner_radius=12,
            border_width=1,
            border_color=BORDER
        )
        table_frame.grid(
            row=3, column=0,
            sticky="nsew"
        )

        table_frame.grid_columnconfigure(0, weight=1)
        table_frame.grid_rowconfigure(1, weight=1)

        table_header = ctk.CTkFrame(
            table_frame,
            fg_color="transparent"
        )
        table_header.grid(
            row=0, column=0,
            columnspan=2,
            sticky="ew",
            padx=14,
            pady=(5, 3)
        )

        ctk.CTkLabel(
            table_header,
            text="Book Inventory",
            font=("Segoe UI", 14, "bold"),
            text_color=TEXT
        ).pack(side="left")

        ctk.CTkLabel(
            table_header,
            text=" LIVE DATA ",
            font=("Segoe UI", 8, "bold"),
            text_color=GREEN,
            fg_color="#E7F8F2",
            corner_radius=5
        ).pack(side="right", padx=3, pady=1)

        # =================================================
        # TABLE STYLE
        # =================================================

        style = ttk.Style()

        try:
            style.theme_use("clam")
        except Exception:
            pass

        style.configure(
            "LibraryPro.Treeview",
            background=WHITE,
            foreground=TEXT,
            fieldbackground=WHITE,
            font=("Segoe UI", 10),
            rowheight=30,
            borderwidth=0
        )

        style.configure(
            "LibraryPro.Treeview.Heading",
            background="#EDF3FF",
            foreground=NAVY,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padding=(6, 5)
        )

        style.map(
            "LibraryPro.Treeview",
            background=[("selected", "#DCE9FF")],
            foreground=[("selected", NAVY)]
        )

        style.map(
            "LibraryPro.Treeview.Heading",
            background=[("active", "#DCE8FF")]
        )

        columns = (
            "ID", "ISBN", "Title", "Author",
            "Category", "Copies", "Available"
        )

        table_container = ctk.CTkFrame(
            table_frame,
            fg_color=WHITE,
            corner_radius=8
        )
        table_container.grid(
            row=1, column=0,
            sticky="nsew",
            padx=(10, 0),
            pady=(0, 3)
        )

        table_container.grid_columnconfigure(0, weight=1)
        table_container.grid_rowconfigure(0, weight=1)

        self.table = ttk.Treeview(
            table_container,
            columns=columns,
            show="headings",
            style="LibraryPro.Treeview",
            selectmode="browse"
        )

        widths = {
            "ID": 55,
            "ISBN": 115,
            "Title": 180,
            "Author": 135,
            "Category": 110,
            "Copies": 75,
            "Available": 85
        }

        for column in columns:
            self.table.heading(column, text=column)
            self.table.column(
                column,
                width=widths[column],
                minwidth=50,
                anchor="center",
                stretch=True
            )

        self.table.column("Title", anchor="w")
        self.table.column("Author", anchor="w")

        self.table.tag_configure(
            "even",
            background="#FFFFFF",
            foreground=TEXT
        )
        self.table.tag_configure(
            "odd",
            background="#F6F9FF",
            foreground=TEXT
        )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.table.yview
        )

        horizontal_scrollbar = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=self.table.xview
        )

        self.table.configure(
            yscrollcommand=scrollbar.set,
            xscrollcommand=horizontal_scrollbar.set
        )

        self.table.grid(
            row=0, column=0,
            sticky="nsew"
        )

        scrollbar.grid(
            row=1, column=1,
            sticky="ns",
            padx=(0, 8),
            pady=(0, 3)
        )

        horizontal_scrollbar.grid(
            row=2, column=0,
            sticky="ew",
            padx=(10, 0),
            pady=(0, 3)
        )

        # Initial inventory load
        self.refresh_books()

    # =====================================================
    # FORM INPUT
    # =====================================================

    def make_entry(self, parent, placeholder, row, column):
        field = ctk.CTkFrame(
            parent,
            fg_color="transparent"
        )
        field.grid(
            row=row, column=column,
            padx=7,
            pady=4,
            sticky="ew"
        )
        field.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            field,
            text=placeholder,
            font=("Segoe UI", 10, "bold"),
            text_color="#475569"
        ).grid(
            row=0, column=0,
            sticky="w",
            padx=2,
            pady=(0, 3)
        )

        entry = ctk.CTkEntry(
            field,
            placeholder_text=f"Enter {placeholder.lower()}",
            height=34,
            corner_radius=7,
            border_width=1,
            border_color="#DCE4F0",
            fg_color="#FBFCFF",
            text_color=TEXT,
            placeholder_text_color="#94A3B8",
            font=("Segoe UI", 11)
        )
        entry.grid(
            row=1, column=0,
            sticky="ew"
        )

        return entry

    # =====================================================
    # SAVE BOOK - BACKEND LOGIC PRESERVED
    # =====================================================

    def save_book(self):
        title = self.title_entry.get().strip()
        author = self.author.get().strip()
        isbn = self.isbn.get().strip()
        category = self.category.get().strip()
        publisher = self.publisher.get().strip()
        year_text = self.year.get().strip()
        copies_text = self.copies.get().strip()

        if not title or not author or not copies_text:
            messagebox.showwarning(
                "Missing Details",
                "Book Title, Author and Total Copies are required."
            )
            return

        try:
            copies = int(copies_text)

            if copies < 1:
                raise ValueError

            year = int(year_text) if year_text else None

            if year is not None and not 1000 <= year <= 2100:
                raise ValueError

        except ValueError:
            messagebox.showerror(
                "Invalid Details",
                "Enter a positive copy count and a valid year."
            )
            return

        success, message = add_book(
             isbn, title, author, category,
             publisher, year, copies,
             self.admin_id
            )

        if success:
            messagebox.showinfo("Success", message)

            for entry in (
                self.isbn, self.title_entry, self.author,
                self.category, self.publisher, self.year, self.copies
            ):
                entry.delete(0, "end")

            self.refresh_books()

        else:
            messagebox.showerror("Could Not Add Book", message)

    # =====================================================
    # REFRESH BOOKS - SEARCH LOGIC PRESERVED
    # =====================================================

    def refresh_books(self):
        for item in self.table.get_children():
            self.table.delete(item)

        query = self.search.get().strip().lower()

        books = get_all_books(self.admin_id) or []
        self.book_count.configure(text=str(len(books)))

        for index, book in enumerate(books):
            searchable = " ".join(
                str(book.get(key) or "")
                for key in ("isbn", "title", "author", "category")
            ).lower()

            if query and query not in searchable:
                continue

            self.table.insert(
                "",
                "end",
                values=(
                    book["book_id"],
                    book["isbn"] or "",
                    book["title"],
                    book["author"],
                    book["category"] or "",
                    book["total_copies"],
                    book["available_copies"]
                ),
                tags=(
                    "even" if index % 2 == 0 else "odd",
                )
            )
