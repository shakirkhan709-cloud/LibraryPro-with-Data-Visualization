
import customtkinter as ctk
from tkinter import ttk
import json

from database.history_service import (
    get_book_history,
    get_member_history
)


BG = "#F3F6FC"
WHITE = "#FFFFFF"
NAVY = "#172554"
BLUE = "#2563EB"
TEXT = "#1E293B"
MUTED = "#64748B"
BORDER = "#E2E8F0"


class HistoryPage(ctk.CTkFrame):

    def __init__(self, parent, admin_id):
        super().__init__(parent, fg_color=BG)
        self.admin_id = admin_id

        self.current_type = "Books"
        self.search_text = ctk.StringVar()
        self.all_records = []

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self.create_header()
        self.create_summary()
        self.create_content()

        self.search_text.trace_add(
            "write", lambda *_: self.render_records()
        )

        self.load_history()

    # ---------------- HEADER ----------------

    def create_header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(
            row=0, column=0, sticky="ew",
            padx=24, pady=(18, 8)
        )

        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="Activity History",
            font=("Segoe UI", 25, "bold"),
            text_color=NAVY
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            header,
            text="A complete record of book and member changes",
            font=("Segoe UI", 12),
            text_color=MUTED
        ).grid(row=1, column=0, sticky="w", pady=(3, 0))

        ctk.CTkButton(
            header,
            text="↻  Refresh",
            width=105,
            height=34,
            corner_radius=8,
            fg_color=BLUE,
            hover_color="#1D4ED8",
            command=self.load_history
        ).grid(row=0, column=1, rowspan=2, padx=(10, 0))

    # ---------------- SUMMARY CARDS ----------------

    def create_summary(self):
        cards = ctk.CTkFrame(self, fg_color="transparent")
        cards.grid(
            row=1, column=0, sticky="ew",
            padx=24, pady=(5, 12)
        )

        cards.grid_columnconfigure((0, 1, 2), weight=1)

        self.book_count = self.make_stat_card(
            cards, 0, "BOOK ACTIVITIES", "0", "#2563EB", "▤"
        )
        self.member_count = self.make_stat_card(
            cards, 1, "MEMBER ACTIVITIES", "0", "#0F766E", "♙"
        )
        self.total_count = self.make_stat_card(
            cards, 2, "TOTAL ACTIVITIES", "0", "#7C3AED", "↗"
        )

    def make_stat_card(self, parent, column, title, value, accent, symbol):
        card = ctk.CTkFrame(
            parent,
            fg_color=WHITE,
            corner_radius=12,
            border_width=1,
            border_color=BORDER
        )
        card.grid(
            row=0, column=column, sticky="ew",
            padx=(0 if column == 0 else 7, 7 if column < 2 else 0)
        )
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            card,
            text=title,
            font=("Segoe UI", 10, "bold"),
            text_color=MUTED
        ).grid(row=0, column=0, sticky="w", padx=15, pady=(13, 2))

        value_label = ctk.CTkLabel(
            card,
            text=value,
            font=("Segoe UI", 24, "bold"),
            text_color=accent
        )
        value_label.grid(
            row=1, column=0, sticky="w",
            padx=15, pady=(0, 12)
        )

        ctk.CTkLabel(
            card,
            text=symbol,
            font=("Segoe UI", 23, "bold"),
            text_color=accent
        ).grid(row=0, column=1, rowspan=2, padx=16)

        return value_label

    # ---------------- MAIN CONTENT ----------------

    def create_content(self):
        panel = ctk.CTkFrame(
            self,
            fg_color=WHITE,
            corner_radius=14,
            border_width=1,
            border_color=BORDER
        )
        panel.grid(
            row=2, column=0, sticky="nsew",
            padx=24, pady=(0, 20)
        )

        panel.grid_columnconfigure(0, weight=1)
        panel.grid_rowconfigure(1, weight=1)

        toolbar = ctk.CTkFrame(panel, fg_color="transparent")
        toolbar.grid(
            row=0, column=0, sticky="ew",
            padx=16, pady=14
        )
        toolbar.grid_columnconfigure(2, weight=1)

        self.books_button = ctk.CTkButton(
            toolbar,
            text="▤  Books",
            width=115,
            height=36,
            corner_radius=8,
            fg_color=BLUE,
            hover_color="#1D4ED8",
            command=lambda: self.change_type("Books")
        )
        self.books_button.grid(row=0, column=0, padx=(0, 7))

        self.members_button = ctk.CTkButton(
            toolbar,
            text="♙  Members",
            width=125,
            height=36,
            corner_radius=8,
            fg_color="#EDF2FA",
            text_color=NAVY,
            hover_color="#DDE7F5",
            command=lambda: self.change_type("Members")
        )
        self.members_button.grid(row=0, column=1)

        self.search_entry = ctk.CTkEntry(
            toolbar,
            textvariable=self.search_text,
            placeholder_text="Search name, action or ID...",
            height=36,
            width=240,
            corner_radius=8,
            border_color=BORDER
        )
        self.search_entry.grid(row=0, column=3, sticky="e")

        table_frame = ctk.CTkFrame(panel, fg_color=WHITE)
        table_frame.grid(
            row=1, column=0, sticky="nsew",
            padx=16, pady=(0, 8)
        )
        table_frame.grid_columnconfigure(0, weight=1)
        table_frame.grid_rowconfigure(0, weight=1)

        style = ttk.Style()

        style.configure(
            "LibraryHistory.Treeview",
            rowheight=39,
            font=("Segoe UI", 10),
            background=WHITE,
            foreground=TEXT,
            fieldbackground=WHITE,
            borderwidth=0
        )
        style.configure(
            "LibraryHistory.Treeview.Heading",
            font=("Segoe UI", 10, "bold"),
            background="#EDF2FA",
            foreground=NAVY,
            padding=(9, 11),
            relief="flat"
        )
        style.map(
            "LibraryHistory.Treeview",
            background=[("selected", "#DBEAFE")],
            foreground=[("selected", NAVY)]
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=("date", "name", "record_id", "action", "details"),
            show="headings",
            style="LibraryHistory.Treeview"
        )

        columns = [
            ("date", "DATE & TIME", 145),
            ("name", "BOOK / MEMBER", 190),
            ("record_id", "RECORD ID", 90),
            ("action", "ACTION", 100),
            ("details", "ACTIVITY DETAILS", 300)
        ]

        for key, heading, width in columns:
            self.tree.heading(key, text=heading)
            self.tree.column(
                key,
                width=width,
                minwidth=70,
                anchor="w",
                stretch=(key == "details")
            )

        scroll_y = ttk.Scrollbar(
            table_frame, orient="vertical",
            command=self.tree.yview
        )
        scroll_x = ttk.Scrollbar(
            table_frame, orient="horizontal",
            command=self.tree.xview
        )

        self.tree.configure(
            yscrollcommand=scroll_y.set,
            xscrollcommand=scroll_x.set
        )

        self.tree.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")

        self.tree.tag_configure(
            "ADDED", foreground="#15803D"
        )
        self.tree.tag_configure(
            "UPDATED", foreground="#1D4ED8"
        )
        self.tree.tag_configure(
            "DELETED", foreground="#B91C1C"
        )

        footer = ctk.CTkFrame(panel, fg_color="transparent")
        footer.grid(
            row=2, column=0, sticky="ew",
            padx=18, pady=(4, 12)
        )
        footer.grid_columnconfigure(0, weight=1)

        self.status_label = ctk.CTkLabel(
            footer,
            text="Loading history...",
            font=("Segoe UI", 11),
            text_color=MUTED
        )
        self.status_label.grid(row=0, column=0, sticky="w")

        self.count_label = ctk.CTkLabel(
            footer,
            text="0 records",
            font=("Segoe UI", 11, "bold"),
            text_color=NAVY
        )
        self.count_label.grid(row=0, column=1, sticky="e")

    # ---------------- HISTORY DATA ----------------

    def change_type(self, history_type):
        self.current_type = history_type

        if history_type == "Books":
            self.books_button.configure(
                fg_color=BLUE, text_color=WHITE
            )
            self.members_button.configure(
                fg_color="#EDF2FA", text_color=NAVY
            )
        else:
            self.members_button.configure(
                fg_color=BLUE, text_color=WHITE
            )
            self.books_button.configure(
                fg_color="#EDF2FA", text_color=NAVY
            )

        self.search_text.set("")
        self.load_history()

    def load_history(self):
        try:
            self.book_records = get_book_history(self.admin_id) or []
            self.member_records = get_member_history(self.admin_id) or []

            self.book_count.configure(
                text=str(len(self.book_records))
            )
            self.member_count.configure(
                text=str(len(self.member_records))
            )
            self.total_count.configure(
                text=str(
                    len(self.book_records) + len(self.member_records)
                )
            )

            self.all_records = (
                self.book_records
                if self.current_type == "Books"
                else self.member_records
            )

            self.render_records()

        except Exception as error:
            self.status_label.configure(
                text=f"History loading failed: {error}"
            )

    @staticmethod
    def format_details(raw_details, action):
        try:
            details = (
                json.loads(raw_details)
                if isinstance(raw_details, str)
                else raw_details
            )
        except (ValueError, TypeError):
            return str(raw_details or "No details available")

        if not isinstance(details, dict):
            return str(details or "No details available")

        if action == "UPDATED":
            before = details.get("before", {})
            after = details.get("after", {})

            if isinstance(before, dict) and isinstance(after, dict):
                changed = []
                for key, value in after.items():
                    if before.get(key) != value:
                        changed.append(
                            f"{key.replace('_', ' ').title()}: "
                            f"{before.get(key, '—')} → {value}"
                        )
                if changed:
                    return " | ".join(changed[:3])

        readable = [
            f"{key.replace('_', ' ').title()}: {value}"
            for key, value in details.items()
            if value not in (None, "")
        ]

        return " | ".join(readable[:3]) or "Activity recorded"

    def render_records(self):
        if not hasattr(self, "tree"):
            return

        for item in self.tree.get_children():
            self.tree.delete(item)

        search = self.search_text.get().strip().lower()
        shown = 0

        for record in self.all_records:
            name = str(record.get("record_name") or "Unknown")
            action = str(record.get("action") or "ACTIVITY").upper()
            id_key = (
                "book_id" if self.current_type == "Books"
                else "member_id"
            )
            record_id = record.get(id_key) or "—"
            changed_at = str(record.get("changed_at") or "")
            history_id = str(record.get("history_id") or "")
            details = self.format_details(
                record.get("details"), action
            )

            searchable = (
                f"{name} {action} {record_id} "
                f"{changed_at} {details} {history_id}"
            ).lower()

            if search and search not in searchable:
                continue

            self.tree.insert(
                "",
                "end",
                values=(
                    changed_at,
                    name,
                    f"#{record_id}",
                    action,
                    details
                ),
                tags=(action,)
            )
            shown += 1

        self.count_label.configure(
            text=f"{shown} records"
        )

        if not self.all_records:
            self.status_label.configure(
                text="No history records available yet."
            )
        elif shown == 0:
            self.status_label.configure(
                text="No matching records found."
            )
        else:
            self.status_label.configure(
                text="History synced with MySQL"
            )
