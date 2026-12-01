
import customtkinter as ctk
from tkinter import ttk, messagebox

from database.book_service import get_all_books
from database.member_service import get_all_members
from database.transaction_service import (
    issue_book,
    return_book,
    get_all_transactions,
)


class IssueReturnPage(ctk.CTkFrame):

    def __init__(self, parent, admin_id):
        super().__init__(parent, fg_color="transparent")
        self.admin_id = admin_id

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self.book_map = {}
        self.member_map = {}

        # Professional table styling
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "LibraryPro.Treeview",
            background="#FFFFFF",
            foreground="#263449",
            fieldbackground="#FFFFFF",
            rowheight=36,
            borderwidth=0,
            font=("Segoe UI", 10),
        )

        style.configure(
            "LibraryPro.Treeview.Heading",
            background="#EEF3FA",
            foreground="#172554",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padding=(8, 11),
        )

        style.map(
            "LibraryPro.Treeview",
            background=[("selected", "#DBEAFE")],
            foreground=[("selected", "#172554")],
        )

        # Header - Compact Issue / Return Layout
        header = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        header.grid(
            row=0,
            column=0,
            sticky="ew",
            pady=(0, 8)
        )
        header.grid_columnconfigure(0, weight=1)

        self.transaction_count = ctk.CTkLabel(
            header,
            text="0 TRANSACTIONS",
            font=("Segoe UI", 11, "bold"),
            text_color="#1D4ED8",
            fg_color="#DBEAFE",
            corner_radius=8,
            padx=14,
            pady=9,
        )
        self.transaction_count.grid(
            row=0,
            column=1,
            sticky="e",
            padx=(12, 0)
        )

        # Issue / Return panel
        form = ctk.CTkFrame(
            self,
            fg_color="#FFFFFF",
            corner_radius=16,
            border_width=1,
            border_color="#E4EAF3",
        )
        form.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        form.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(
            form,
            text="📚  New Book Transaction",
            font=("Segoe UI", 16, "bold"),
            text_color="#172554",
        ).grid(
            row=0, column=0, columnspan=2,
            sticky="w", padx=20, pady=(18, 4)
        )

        ctk.CTkLabel(
            form,
            text="Choose an available book and an active library member.",
            font=("Segoe UI", 11),
            text_color="#718096",
        ).grid(
            row=1, column=0, columnspan=2,
            sticky="w", padx=20, pady=(0, 14)
        )

        ctk.CTkLabel(
            form,
            text="SELECT BOOK",
            font=("Segoe UI", 10, "bold"),
            text_color="#64748B",
        ).grid(row=2, column=0, sticky="w", padx=20, pady=(0, 6))

        ctk.CTkLabel(
            form,
            text="SELECT ACTIVE MEMBER",
            font=("Segoe UI", 10, "bold"),
            text_color="#64748B",
        ).grid(row=2, column=1, sticky="w", padx=20, pady=(0, 6))

        self.book_combo = ctk.CTkComboBox(
            form,
            values=["Loading books"],
            state="readonly",
            height=42,
            corner_radius=9,
            border_color="#D8E1EE",
            button_color="#2563EB",
            button_hover_color="#1D4ED8",
            dropdown_fg_color="#FFFFFF",
            dropdown_text_color="#172033",
            font=("Segoe UI", 11),
        )
        self.book_combo.grid(
            row=3, column=0, sticky="ew",
            padx=(20, 10), pady=(0, 16)
        )

        self.member_combo = ctk.CTkComboBox(
            form,
            values=["Loading members"],
            state="readonly",
            height=42,
            corner_radius=9,
            border_color="#D8E1EE",
            button_color="#2563EB",
            button_hover_color="#1D4ED8",
            dropdown_fg_color="#FFFFFF",
            dropdown_text_color="#172033",
            font=("Segoe UI", 11),
        )
        self.member_combo.grid(
            row=3, column=1, sticky="ew",
            padx=(10, 20), pady=(0, 16)
        )

        ctk.CTkButton(
            form,
            text="＋  Issue Book",
            height=42,
            corner_radius=9,
            fg_color="#2563EB",
            hover_color="#1D4ED8",
            font=("Segoe UI", 12, "bold"),
            command=self.issue_selected,
        ).grid(
            row=4, column=0, sticky="ew",
            padx=(20, 10), pady=(0, 20)
        )

        ctk.CTkButton(
            form,
            text="↩  Return Selected Book",
            height=42,
            corner_radius=9,
            fg_color="#0F766E",
            hover_color="#115E59",
            font=("Segoe UI", 12, "bold"),
            command=self.return_selected,
        ).grid(
            row=4, column=1, sticky="ew",
            padx=(10, 20), pady=(0, 20)
        )

        # Transactions section
        table_frame = ctk.CTkFrame(
            self,
            fg_color="#FFFFFF",
            corner_radius=16,
            border_width=1,
            border_color="#E4EAF3",
        )
        table_frame.grid(row=2, column=0, sticky="nsew")
        table_frame.grid_columnconfigure(0, weight=1)
        table_frame.grid_rowconfigure(1, weight=1)

        table_header = ctk.CTkFrame(
            table_frame, fg_color="transparent"
        )
        table_header.grid(
            row=0, column=0, columnspan=2,
            sticky="ew", padx=18, pady=(16, 10)
        )
        table_header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            table_header,
            text="Transaction History",
            font=("Segoe UI", 16, "bold"),
            text_color="#172554",
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            table_header,
            text="⟳  Refresh",
            width=105,
            height=32,
            corner_radius=8,
            fg_color="#EFF6FF",
            hover_color="#DBEAFE",
            text_color="#1D4ED8",
            font=("Segoe UI", 11, "bold"),
            command=self.refresh_data,
        ).grid(row=0, column=1, sticky="e")

        columns = (
            "ID", "Book", "Member",
            "Issue Date", "Due Date",
            "Return Date", "Status", "Fine"
        )

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=10,
            style="LibraryPro.Treeview",
        )

        widths = (55, 190, 155, 105, 105, 105, 95, 85)

        for column, width in zip(columns, widths):
            self.table.heading(column, text=column)
            self.table.column(
                column,
                width=width,
                minwidth=60,
                anchor="center",
                stretch=True,
            )

        self.table.tag_configure(
            "issued",
            background="#EFF6FF",
            foreground="#1D4ED8",
        )
        self.table.tag_configure(
            "returned",
            background="#F0FDF4",
            foreground="#166534",
        )
        self.table.tag_configure(
            "overdue",
            background="#FFF7ED",
            foreground="#C2410C",
        )
        self.table.tag_configure(
            "normal",
            background="#FFFFFF",
            foreground="#263449",
        )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.table.yview,
        )
        horizontal_scrollbar = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=self.table.xview,
        )

        self.table.configure(
            yscrollcommand=scrollbar.set,
            xscrollcommand=horizontal_scrollbar.set,
        )

        self.table.grid(
            row=1, column=0, sticky="nsew",
            padx=(12, 0), pady=(0, 0)
        )
        scrollbar.grid(row=1, column=1, sticky="ns", padx=(0, 12))
        horizontal_scrollbar.grid(
            row=2, column=0, sticky="ew",
            padx=12, pady=(0, 12)
        )

        # Initial data load
        self.refresh_data()

    def refresh_data(self):
        # Refresh available books
        books = get_all_books(self.admin_id)
        self.book_map = {}

        for book in books:
            if book["available_copies"] > 0:
                label = (
                    f'{book["book_id"]} | {book["title"]} '
                    f'(Available: {book["available_copies"]})'
                )
                self.book_map[label] = book["book_id"]

        book_options = list(self.book_map.keys()) or [
            "No books available"
        ]
        self.book_combo.configure(values=book_options)
        self.book_combo.set(book_options[0])

        # Refresh active members
        members = get_all_members(self.admin_id)
        self.member_map = {}

        for member in members:
            if member["is_active"]:
                label = (
                    f'{member["member_id"]} | '
                    f'{member["full_name"]}'
                )
                self.member_map[label] = member["member_id"]

        member_options = list(self.member_map.keys()) or [
            "No active members"
        ]
        self.member_combo.configure(values=member_options)
        self.member_combo.set(member_options[0])

        # Refresh transaction table
        for item in self.table.get_children():
            self.table.delete(item)

        transactions = get_all_transactions(self.admin_id)
        self.transaction_count.configure(
            text=f"{len(transactions)} TRANSACTIONS"
        )

        for transaction in transactions:
            status = transaction["status"]

            if status == "Issued":
                row_tag = "issued"
            elif status == "Returned":
                row_tag = "returned"
            elif status == "Overdue":
                row_tag = "overdue"
            else:
                row_tag = "normal"

            self.table.insert(
                "",
                "end",
                values=(
                    transaction["transaction_id"],
                    transaction["book_title"],
                    transaction["member_name"],
                    transaction["issue_date"],
                    transaction["due_date"],
                    transaction["return_date"] or "-",
                    status,
                    f'{transaction["fine_amount"]:.2f}',
                ),
                tags=(row_tag,),
            )

    def issue_selected(self):
        book_label = self.book_combo.get()
        member_label = self.member_combo.get()

        if book_label not in self.book_map:
            messagebox.showwarning(
                "Select Book",
                "Please select an available book."
            )
            return

        if member_label not in self.member_map:
            messagebox.showwarning(
                "Select Member",
                "Please select an active member."
            )
            return

        book_id = self.book_map[book_label]
        member_id = self.member_map[member_label]

        success, message = issue_book(
            book_id,
            member_id,
            self.admin_id
        )

        if success:
            messagebox.showinfo("Success", message)
        else:
            messagebox.showerror("Issue Failed", message)

        self.refresh_data()

    def return_selected(self):
        selection = self.table.selection()

        if not selection:
            messagebox.showwarning(
                "Select Transaction",
                "Please select a transaction from the table."
            )
            return

        values = self.table.item(selection[0], "values")

        transaction_id = int(values[0])
        status = values[6]

        if status != "Issued":
            messagebox.showwarning(
                "Already Returned",
                "Please select a book whose status is Issued."
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Return",
            f"Return '{values[1]}' from {values[2]}?"
        )

        if not confirm:
            return

        success, message = return_book(transaction_id)

        if success:
            messagebox.showinfo("Success", message)
        else:
            messagebox.showerror("Return Failed", message)

        self.refresh_data()
