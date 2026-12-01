
import customtkinter as ctk

from tkinter import ttk, messagebox

from database.member_service import (
    add_member,
    get_all_members,
    update_member,
    delete_member
)


# =========================================================
# LIBRARYPRO - PREMIUM MEMBERS DIRECTORY
# =========================================================

BG = "#F3F6FC"
WHITE = "#FFFFFF"
NAVY = "#172554"
BLUE = "#2563EB"
BLUE_HOVER = "#1D4ED8"
TEXT = "#334155"
MUTED = "#64748B"
BORDER = "#E2E8F0"
GREEN = "#15803D"
RED = "#DC2626"


class MembersPage(ctk.CTkFrame):

    def __init__(self, parent, admin_id):
        super().__init__(parent, fg_color=BG, corner_radius=0)
        self.admin_id = admin_id

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        # -------------------------------------------------
        # REGISTRATION CARD
        # -------------------------------------------------

        form = ctk.CTkFrame(
            self,
            fg_color=WHITE,
            corner_radius=15,
            border_width=1,
            border_color=BORDER
        )

        form.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=25,
            pady=(5, 8)
        )

        form.grid_columnconfigure((0, 1), weight=1)

        form_header = ctk.CTkFrame(
            form,
            fg_color="transparent"
        )

        form_header.grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="ew",
            padx=18,
            pady=(12, 2)
        )

        ctk.CTkLabel(
            form_header,
            text="＋  Register New Member",
            font=("Arial", 16, "bold"),
            text_color=NAVY
        ).pack(anchor="w")

        ctk.CTkLabel(
            form_header,
            text="Enter the member details below",
            font=("Arial", 11),
            text_color=MUTED
        ).pack(anchor="w", pady=(2, 0))

        self.name_entry = self.create_field(
            form, "Full Name *", 1, 0
        )

        self.email_entry = self.create_field(
            form, "Email Address", 1, 1
        )

        self.phone_entry = self.create_field(
            form, "Phone Number", 2, 0
        )

        self.department_entry = self.create_field(
            form, "Department", 2, 1
        )

        self.register_button = ctk.CTkButton(
            form,
            text="＋  Register Member",
            font=("Arial", 13, "bold"),
            height=38,
            corner_radius=9,
            fg_color=BLUE,
            hover_color=BLUE_HOVER,
            command=self.register_member
        )

        self.register_button.grid(
            row=3,
            column=0,
            columnspan=2,
            sticky="ew",
            padx=18,
            pady=(4, 15)
        )

        # -------------------------------------------------
        # TOOLBAR + SEARCH + ACTION BUTTONS
        # -------------------------------------------------

        toolbar = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        toolbar.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=25,
            pady=(0, 10)
        )

        toolbar.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            toolbar,
            text="All Members",
            font=("Arial", 17, "bold"),
            text_color=NAVY
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=(0, 15)
        )

        self.search_entry = ctk.CTkEntry(
            toolbar,
            placeholder_text=(
                "⌕  Search name, email, phone or department..."
            ),
            height=37,
            corner_radius=9,
            border_width=1,
            border_color=BORDER,
            fg_color=WHITE,
            text_color=TEXT,
            placeholder_text_color="#94A3B8",
            font=("Arial", 12)
        )

        self.search_entry.grid(
            row=0,
            column=1,
            sticky="ew",
            padx=(0, 8)
        )

        self.search_entry.bind(
            "<KeyRelease>",
            lambda event: self.refresh_members()
        )

        self.edit_button = ctk.CTkButton(
            toolbar,
            text="✎ Edit Selected",
            width=125,
            height=37,
            corner_radius=9,
            font=("Arial", 11, "bold"),
            fg_color=BLUE,
            hover_color=BLUE_HOVER,
            command=self.edit_member
        )

        self.edit_button.grid(
            row=0,
            column=2,
            padx=(0, 7)
        )

        self.delete_button = ctk.CTkButton(
            toolbar,
            text="Delete Selected",
            width=125,
            height=37,
            corner_radius=9,
            font=("Arial", 11, "bold"),
            fg_color=RED,
            hover_color="#B91C1C",
            command=self.remove_member
        )

        self.delete_button.grid(
            row=0,
            column=3
        )

        # -------------------------------------------------
        # MEMBERS TABLE CARD
        # -------------------------------------------------

        table_frame = ctk.CTkFrame(
            self,
            fg_color=WHITE,
            corner_radius=14,
            border_width=1,
            border_color=BORDER
        )

        table_frame.grid(
            row=3,
            column=0,
            sticky="nsew",
            padx=25,
            pady=(0, 15)
        )

        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        style = ttk.Style()

        style.configure(
            "Members.Treeview",
            background=WHITE,
            foreground=TEXT,
            fieldbackground=WHITE,
            rowheight=35,
            font=("Arial", 10),
            borderwidth=0
        )

        style.configure(
            "Members.Treeview.Heading",
            background="#EFF4FF",
            foreground=NAVY,
            font=("Arial", 10, "bold"),
            relief="flat",
            padding=(8, 10)
        )

        style.map(
            "Members.Treeview",
            background=[("selected", "#DBEAFE")],
            foreground=[("selected", NAVY)]
        )

        style.map(
            "Members.Treeview.Heading",
            background=[("active", "#E2EAFE")]
        )

        columns = (
            "ID",
            "Name",
            "Email",
            "Phone",
            "Department",
            "Status"
        )

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            style="Members.Treeview",
            selectmode="browse"
        )

        headings = {
            "ID": "ID",
            "Name": "MEMBER NAME",
            "Email": "EMAIL ADDRESS",
            "Phone": "PHONE",
            "Department": "DEPARTMENT",
            "Status": "STATUS"
        }

        widths = {
            "ID": 55,
            "Name": 180,
            "Email": 200,
            "Phone": 120,
            "Department": 150,
            "Status": 90
        }

        for column in columns:
            self.table.heading(
                column,
                text=headings[column],
                anchor="w"
            )

            self.table.column(
                column,
                width=widths[column],
                minwidth=45,
                anchor="w",
                stretch=True
            )

        self.table.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(12, 0),
            pady=12
        )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.table.yview
        )

        scrollbar.grid(
            row=0,
            column=1,
            sticky="ns",
            padx=(0, 8),
            pady=12
        )

        self.table.configure(
            yscrollcommand=scrollbar.set
        )

        self.table.tag_configure(
            "even",
            background="#FFFFFF"
        )

        self.table.tag_configure(
            "odd",
            background="#F8FAFF"
        )

        self.table.tag_configure(
            "active",
            foreground=GREEN
        )

        self.table.tag_configure(
            "inactive",
            foreground=RED
        )

        # Double-click a row to edit.
        self.table.bind(
            "<Double-1>",
            lambda event: self.edit_member()
        )

        self.refresh_members()

    # =====================================================
    # INPUT FIELD DESIGN
    # =====================================================

    def create_field(self, parent, label, row, column):

        field_frame = ctk.CTkFrame(
            parent,
            fg_color="transparent"
        )

        field_frame.grid(
            row=row,
            column=column,
            sticky="ew",
            padx=18,
            pady=(5, 7)
        )

        field_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            field_frame,
            text=label,
            font=("Arial", 11, "bold"),
            text_color=TEXT
        ).grid(
            row=0,
            column=0,
            sticky="w",
            pady=(0, 5)
        )

        entry = ctk.CTkEntry(
            field_frame,
            height=36,
            corner_radius=8,
            border_width=1,
            border_color=BORDER,
            fg_color="#FBFCFF",
            text_color=TEXT,
            placeholder_text=(
                "Enter " + label.replace(" *", "").lower()
            ),
            placeholder_text_color="#94A3B8",
            font=("Arial", 12)
        )

        entry.grid(
            row=1,
            column=0,
            sticky="ew"
        )

        return entry

    # =====================================================
    # REGISTER MEMBER
    # =====================================================

    def register_member(self):

        name = self.name_entry.get().strip()
        email = self.email_entry.get().strip()
        phone = self.phone_entry.get().strip()
        department = self.department_entry.get().strip()

        if not name:
            messagebox.showwarning(
                "Missing Information",
                "Please enter the member's full name.",
                parent=self.winfo_toplevel()
            )
            return

        success, message = add_member(
             name,
             email,
             phone,
             department,
             self.admin_id
           )

        if success:
            messagebox.showinfo(
                "Registration Successful",
                message,
                parent=self.winfo_toplevel()
            )

            for entry in (
                self.name_entry,
                self.email_entry,
                self.phone_entry,
                self.department_entry
            ):
                entry.delete(0, "end")

            self.refresh_members()

        else:
            messagebox.showerror(
                "Registration Failed",
                message,
                parent=self.winfo_toplevel()
            )

    # =====================================================
    # GET SELECTED MEMBER
    # =====================================================

    def get_selected_member(self):

        selected = self.table.selection()

        if not selected:
            messagebox.showwarning(
                "No Member Selected",
                "Please select a member from the table first.",
                parent=self.winfo_toplevel()
            )
            return None

        values = self.table.item(
            selected[0],
            "values"
        )

        return {
            "member_id": values[0],
            "full_name": values[1],
            "email": values[2],
            "phone": values[3],
            "department": values[4],
            "status": values[5]
        }

    # =====================================================
    # EDIT MEMBER - SEPARATE POPUP
    # =====================================================

    def edit_member(self):

        member = self.get_selected_member()

        if not member:
            return

        popup = ctk.CTkToplevel(self)

        popup.title("Edit Member | LibraryPro")
        popup.geometry("490x500")
        popup.resizable(False, False)
        popup.configure(fg_color=BG)

        popup.transient(self.winfo_toplevel())

        card = ctk.CTkFrame(
            popup,
            fg_color=WHITE,
            corner_radius=16,
            border_width=1,
            border_color=BORDER
        )

        card.pack(
            fill="both",
            expand=True,
            padx=22,
            pady=22
        )

        ctk.CTkLabel(
            card,
            text="✎  Edit Member Details",
            font=("Arial", 19, "bold"),
            text_color=NAVY
        ).pack(
            anchor="w",
            padx=22,
            pady=(20, 4)
        )

        ctk.CTkLabel(
            card,
            text=f"Member ID: {member['member_id']}",
            font=("Arial", 11),
            text_color=MUTED
        ).pack(
            anchor="w",
            padx=22,
            pady=(0, 10)
        )

        fields_frame = ctk.CTkFrame(
            card,
            fg_color="transparent"
        )

        fields_frame.pack(
            fill="x",
            padx=22
        )

        name_entry = self.create_field(
            fields_frame,
            "Full Name *",
            0,
            0
        )

        email_entry = self.create_field(
            fields_frame,
            "Email Address",
            1,
            0
        )

        phone_entry = self.create_field(
            fields_frame,
            "Phone Number",
            2,
            0
        )

        department_entry = self.create_field(
            fields_frame,
            "Department",
            3,
            0
        )

        # Load existing values into the popup.
        name_entry.insert(0, member["full_name"])

        email_entry.insert(
            0,
            "" if member["email"] == "-" else member["email"]
        )

        phone_entry.insert(
            0,
            "" if member["phone"] == "-" else member["phone"]
        )

        department_entry.insert(
            0,
            "" if member["department"] == "-"
            else member["department"]
        )

        def save_changes():

            name = name_entry.get().strip()
            email = email_entry.get().strip()
            phone = phone_entry.get().strip()
            department = department_entry.get().strip()

            if not name:
                messagebox.showwarning(
                    "Missing Information",
                    "Full name is required.",
                    parent=popup
                )
                return

            success, message = update_member(
                   member["member_id"],
                   name,
                   email,
                   phone,
                   department,
                   self.admin_id
                )
            if success:
                messagebox.showinfo(
                    "Update Successful",
                    message,
                    parent=popup
                )

                popup.destroy()
                self.refresh_members()

            else:
                messagebox.showerror(
                    "Update Failed",
                    message,
                    parent=popup
                )

        buttons = ctk.CTkFrame(
            card,
            fg_color="transparent"
        )

        buttons.pack(
            fill="x",
            padx=22,
            pady=(14, 20)
        )

        ctk.CTkButton(
            buttons,
            text="Cancel",
            height=38,
            width=110,
            fg_color="#E2E8F0",
            hover_color="#CBD5E1",
            text_color=NAVY,
            command=popup.destroy
        ).pack(
            side="left",
            expand=True,
            padx=(0, 7)
        )

        ctk.CTkButton(
            buttons,
            text="Save Changes",
            height=38,
            width=150,
            fg_color=BLUE,
            hover_color=BLUE_HOVER,
            font=("Arial", 12, "bold"),
            command=save_changes
        ).pack(
            side="left",
            expand=True,
            padx=(7, 0)
        )

        popup.update_idletasks()

        # Center the popup on the application window.
        parent_window = self.winfo_toplevel()

        x = (
            parent_window.winfo_rootx()
            + (parent_window.winfo_width() - popup.winfo_width()) // 2
        )

        y = (
            parent_window.winfo_rooty()
            + (parent_window.winfo_height() - popup.winfo_height()) // 2
        )

        popup.geometry(f"+{max(0, x)}+{max(0, y)}")

        popup.grab_set()
        name_entry.focus_set()

    # =====================================================
    # DELETE MEMBER - SAFE DELETE
    # =====================================================

    def remove_member(self):

        member = self.get_selected_member()

        if not member:
            return

        confirm = messagebox.askyesno(
            "Confirm Member Deletion",
            (
                f"Delete member '{member['full_name']}'?\n\n"
                "If this member has linked transactions, "
                "the database will prevent deletion and "
                "the transaction history will be preserved."
            ),
            icon="warning",
            parent=self.winfo_toplevel()
        )

        if not confirm:
            return

        success, message = delete_member(
                member["member_id"],
                self.admin_id
            )

        if success:
            messagebox.showinfo(
                "Member Deleted",
                message,
                parent=self.winfo_toplevel()
            )

            self.refresh_members()

        else:
            messagebox.showerror(
                "Unable to Delete Member",
                message,
                parent=self.winfo_toplevel()
            )

    # =====================================================
    # REFRESH AND SEARCH MEMBERS
    # =====================================================

    def refresh_members(self):

        for item in self.table.get_children():
            self.table.delete(item)

        search_text = self.search_entry.get().strip().lower()

        members = get_all_members(self.admin_id)

        for index, member in enumerate(members):

            searchable = " ".join(
                str(member.get(key) or "")
                for key in (
                    "full_name",
                    "email",
                    "phone",
                    "department"
                )
            ).lower()

            if search_text and search_text not in searchable:
                continue

            is_active = bool(member.get("is_active"))
            status = "Active" if is_active else "Inactive"

            row_tag = "even" if index % 2 == 0 else "odd"
            status_tag = "active" if is_active else "inactive"

            self.table.insert(
                "",
                "end",
                values=(
                    member["member_id"],
                    member["full_name"],
                    member.get("email") or "-",
                    member.get("phone") or "-",
                    member.get("department") or "-",
                    status
                ),
                tags=(row_tag, status_tag)
            )
