import os
import shutil
import json
import hmac
import hashlib
import secrets
import customtkinter as ctk
from tkinter import filedialog
from tkinter import messagebox
from ui.history_page import HistoryPage
from PIL import Image
from ui.visualization_page import VisualizationPage

from database.dashboard_service import (
    get_dashboard_stats,
    get_recent_activity,
)
from ui.books_page import BooksPage
from ui.members_page import MembersPage
from ui.issue_return_page import IssueReturnPage
from database.admin_service import (
    ensure_admin_tables,
    admin_exists,
    request_registration_otp,
    verify_registration_otp,
    authenticate_admin,
)
from database.admin_service import (
    get_admin_profile,
    update_admin_profile,
)

# =========================================================
# LIBRARYPRO - PREMIUM UI THEME
# =========================================================

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

BG = "#F3F6FC"
NAVY = "#111C36"
NAVY_LIGHT = "#1B2B4B"
BLUE = "#3478F6"
BLUE_HOVER = "#2563EB"
TEXT = "#172033"
MUTED = "#718096"
WHITE = "#FFFFFF"
BORDER = "#E5EAF3"
GREEN = "#0D9488"
PURPLE = "#805AD5"
RED = "#E05260"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CREDENTIAL_FILE = os.path.join(BASE_DIR, "admin_credentials.json")
LOGIN_IMAGE_FILE = os.path.join(BASE_DIR, "assets", "library_login.jpg")


# =========================================================
# PASSWORD HELPERS
# =========================================================

def hash_password(password, salt):
    """Create a salted PBKDF2 password hash."""
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        600_000
    ).hex()


def read_credentials():
    with open(CREDENTIAL_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    if not all(key in data for key in ("username", "salt", "password_hash")):
        raise ValueError("Credential file is incomplete.")

    return data


# =========================================================
# MAIN APPLICATION
# =========================================================

app = ctk.CTk()
app.title("LibraryPro | Smart Library Management")
app.geometry("1250x780")
app.minsize(950, 650)
app.configure(fg_color=BG)

# Build the dashboard first, but keep it hidden until login succeeds.
app.withdraw()


# =========================================================
# MAIN LAYOUT
# =========================================================

sidebar = ctk.CTkFrame(
    app,
    width=235,
    corner_radius=0,
    fg_color=NAVY
)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

content = ctk.CTkFrame(
    app,
    fg_color=BG,
    corner_radius=0
)
content.pack(
    side="left",
    fill="both",
    expand=True,
    padx=22,
    pady=10
)


# =========================================================
# SIDEBAR BRANDING
# =========================================================

brand_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
brand_frame.pack(fill="x", padx=19, pady=(22, 4))

logo = ctk.CTkFrame(
    brand_frame,
    width=43,
    height=43,
    corner_radius=12,
    fg_color=BLUE
)
logo.pack(side="left", padx=(0, 11))
logo.pack_propagate(False)

ctk.CTkLabel(
    logo,
    text="L",
    font=("Segoe UI", 25, "bold"),
    text_color=WHITE
).pack(expand=True)

brand_text = ctk.CTkFrame(brand_frame, fg_color="transparent")
brand_text.pack(side="left", fill="y")

ctk.CTkLabel(
    brand_text,
    text="LibraryPro",
    font=("Segoe UI", 21, "bold"),
    text_color=WHITE
).pack(anchor="w", pady=(0, 1))

ctk.CTkLabel(
    brand_text,
    text="SMART LIBRARY",
    font=("Segoe UI", 9, "bold"),
    text_color="#91A8CF"
).pack(anchor="w")

ctk.CTkLabel(
    sidebar,
    text="WORKSPACE",
    font=("Segoe UI", 10, "bold"),
    text_color="#8294B5"
).pack(anchor="w", padx=23, pady=(28, 9))


# =========================================================
# CONTENT HEADER
# =========================================================

header = ctk.CTkFrame(content, fg_color="transparent")
header.pack(fill="x", pady=(0, 10))

header_left = ctk.CTkFrame(header, fg_color="transparent")
header_left.pack(side="left", fill="x", expand=True)

heading = ctk.CTkLabel(
    header_left,
    text="Dashboard",
    font=("Segoe UI", 27, "bold"),
    text_color=TEXT
)
heading.pack(anchor="w")

ctk.CTkLabel(
    header_left,
    text="Manage your library with clarity and control.",
    font=("Segoe UI", 11),
    text_color=MUTED
).pack(anchor="w", pady=(1, 0))
# =========================================================
# LIBRARYPRO - ADMIN PROFILE BADGE
# =========================================================

current_admin = {}
admin_badge_image = None

admin_badge = ctk.CTkFrame(
    header,
    fg_color=WHITE,
    corner_radius=12,
    border_width=1,
    border_color=BORDER,
    cursor="hand2"
)
admin_badge.pack(side="right", padx=(8, 0), pady=2)

admin_icon = ctk.CTkFrame(
    admin_badge,
    width=36,
    height=36,
    corner_radius=10,
    fg_color="#E8F0FF"
)
admin_icon.pack(side="left", padx=(7, 8), pady=6)
admin_icon.pack_propagate(False)

admin_icon_label = ctk.CTkLabel(
    admin_icon,
    text="A",
    font=("Segoe UI", 15, "bold"),
    text_color=BLUE
)
admin_icon_label.pack(expand=True, fill="both")

admin_name_label = ctk.CTkLabel(
    admin_badge,
    text="LIBRARY ADMIN",
    font=("Segoe UI", 10, "bold"),
    text_color=NAVY
)
admin_name_label.pack(side="left", padx=(0, 6))

admin_arrow_label = ctk.CTkLabel(
    admin_badge,
    text="⌄",
    font=("Segoe UI", 16, "bold"),
    text_color=MUTED
)
admin_arrow_label.pack(side="left", padx=(0, 10))


def refresh_admin_badge():
    """Update the top-right badge with the current admin details."""
    global admin_badge_image

    name = current_admin.get("full_name") or "Library Admin"
    photo_path = current_admin.get("profile_photo")

    admin_name_label.configure(text=name.upper())

    try:
        if photo_path and os.path.isfile(photo_path):
            with Image.open(photo_path) as source:
                photo = source.convert("RGB")

            admin_badge_image = ctk.CTkImage(
                light_image=photo,
                dark_image=photo,
                size=(36, 36)
            )

            admin_icon_label.configure(
                image=admin_badge_image,
                text=""
            )
        else:
            admin_badge_image = None
            initial = name.strip()[:1].upper() or "A"

            admin_icon_label.configure(
                image=None,
                text=initial,
                font=("Segoe UI", 15, "bold"),
                text_color=BLUE
            )

    except Exception:
        admin_badge_image = None
        admin_icon_label.configure(
            image=None,
            text="A",
            text_color=BLUE
        )



def open_admin_profile():
    """Open the redesigned admin profile window."""
    if not current_admin.get("id"):
        return

    try:
        profile = get_admin_profile(current_admin["id"])
        current_admin.update(profile)
        refresh_admin_badge()
    except Exception as error:
        messagebox.showerror(
            "Profile Error",
            f"Could not load admin profile.\n\n{error}"
        )
        return

    # Window setup
    profile_window = ctk.CTkToplevel(app)
    profile_window.title("LibraryPro | Admin Profile")
    profile_window.geometry("560x680")
    profile_window.resizable(False, False)
    profile_window.configure(fg_color=BG)
    profile_window.transient(app)
    profile_window.grab_set()

    profile_window.update_idletasks()
    x = app.winfo_rootx() + (app.winfo_width() - 560) // 2
    y = app.winfo_rooty() + (app.winfo_height() - 680) // 2
    profile_window.geometry(f"+{max(x, 0)}+{max(y, 0)}")

    selected_photo = {"path": profile.get("profile_photo")}
    preview_image = {"image": None}

    # Premium navy header
    header_card = ctk.CTkFrame(
        profile_window,
        fg_color=NAVY,
        corner_radius=0,
        height=145
    )
    header_card.pack(fill="x")
    header_card.pack_propagate(False)

    ctk.CTkLabel(
        header_card,
        text="LIBRARYPRO  /  ACCOUNT SETTINGS",
        font=("Segoe UI", 10, "bold"),
        text_color="#8AB4FF"
    ).pack(anchor="w", padx=28, pady=(20, 7))

    ctk.CTkLabel(
        header_card,
        text="Admin Profile",
        font=("Segoe UI", 25, "bold"),
        text_color=WHITE
    ).pack(anchor="w", padx=28)

    ctk.CTkLabel(
        header_card,
        text="Manage your administrator information",
        font=("Segoe UI", 12),
        text_color="#CFD9EA"
    ).pack(anchor="w", padx=29, pady=(3, 0))

    # Main profile card
    card = ctk.CTkFrame(
        profile_window,
        fg_color=WHITE,
        corner_radius=16,
        border_width=1,
        border_color=BORDER
    )
    card.pack(fill="both", expand=True, padx=22, pady=18)

    # Profile photo and account identity
    identity = ctk.CTkFrame(card, fg_color="transparent")
    identity.pack(fill="x", padx=22, pady=(20, 18))

    photo_border = ctk.CTkFrame(
        identity,
        width=92,
        height=92,
        fg_color="#E8F0FF",
        corner_radius=18,
        border_width=2,
        border_color="#C8D9FF"
    )
    photo_border.pack(side="left", padx=(0, 16))
    photo_border.pack_propagate(False)

    photo_label = ctk.CTkLabel(
        photo_border,
        text="A",
        width=84,
        height=84,
        corner_radius=15,
        fg_color="#E8F0FF",
        text_color=BLUE,
        font=("Segoe UI", 30, "bold")
    )
    photo_label.pack(expand=True, padx=2, pady=2)

    identity_text = ctk.CTkFrame(
        identity,
        fg_color="transparent"
    )
    identity_text.pack(
        side="left",
        fill="both",
        expand=True,
        pady=5
    )

    ctk.CTkLabel(
        identity_text,
        text=profile.get("full_name") or "Library Administrator",
        font=("Segoe UI", 16, "bold"),
        text_color=NAVY,
        anchor="w",
        wraplength=320
    ).pack(anchor="w", pady=(4, 4))

    ctk.CTkLabel(
        identity_text,
        text="LIBRARY ADMINISTRATOR",
        font=("Segoe UI", 9, "bold"),
        text_color=BLUE,
        anchor="w"
    ).pack(anchor="w")

    ctk.CTkLabel(
        identity_text,
        text="Manage your account details below",
        font=("Segoe UI", 10),
        text_color=MUTED,
        anchor="w",
        wraplength=320
    ).pack(anchor="w", pady=(5, 0))

    def refresh_preview():
        path = selected_photo["path"]

        try:
            if path and os.path.isfile(path):
                with Image.open(path) as source:
                    photo = source.convert("RGB")

                preview_image["image"] = ctk.CTkImage(
                    light_image=photo,
                    dark_image=photo,
                    size=(84, 84)
                )

                photo_label.configure(
                    image=preview_image["image"],
                    text=""
                )
            else:
                preview_image["image"] = None
                photo_label.configure(image=None, text="A")

        except Exception:
            preview_image["image"] = None
            photo_label.configure(image=None, text="A")

    refresh_preview()

    def choose_photo():
        path = filedialog.askopenfilename(
            parent=profile_window,
            title="Choose Admin Profile Photo",
            filetypes=[
                ("Image files", "*.png *.jpg *.jpeg *.webp"),
                ("All files", "*.*")
            ]
        )

        if path:
            try:
                with Image.open(path) as image_file:
                    image_file.verify()

                extension = os.path.splitext(path)[1].lower()
                if extension not in (".png", ".jpg", ".jpeg", ".webp"):
                    raise ValueError(
                        "Choose a PNG, JPG, JPEG or WEBP image."
                    )

                selected_photo["path"] = path
                refresh_preview()

            except Exception as error:
                messagebox.showerror(
                    "Invalid Image",
                    str(error),
                    parent=profile_window
                )

    ctk.CTkButton(
        identity_text,
        text="Change Photo",
        width=125,
        height=30,
        corner_radius=8,
        fg_color="#E8F0FF",
        hover_color="#D8E5FF",
        text_color=BLUE,
        font=("Segoe UI", 11, "bold"),
        command=choose_photo
    ).pack(anchor="w", pady=(9, 0))

    # Divider
    ctk.CTkFrame(
        card,
        height=1,
        fg_color=BORDER
    ).pack(fill="x", padx=22, pady=(0, 18))

    # Form heading
    ctk.CTkLabel(
        card,
        text="PERSONAL INFORMATION",
        font=("Segoe UI", 10, "bold"),
        text_color=MUTED
    ).pack(anchor="w", padx=24, pady=(0, 13))

    def add_profile_field(label_text, placeholder, value):
        ctk.CTkLabel(
            card,
            text=label_text,
            font=("Segoe UI", 11, "bold"),
            text_color=NAVY
        ).pack(anchor="w", padx=24, pady=(0, 5))

        entry = ctk.CTkEntry(
            card,
            height=42,
            corner_radius=9,
            border_width=1,
            border_color=BORDER,
            fg_color="#F8FAFD",
            text_color=NAVY,
            placeholder_text=placeholder,
            font=("Segoe UI", 12)
        )
        entry.pack(fill="x", padx=24, pady=(0, 14))
        entry.insert(0, value or "")
        return entry

    name_entry = add_profile_field(
        "Full Name",
        "Enter your full name",
        profile.get("full_name")
    )

    username_entry = add_profile_field(
        "Username",
        "Enter your username",
        profile.get("username")
    )

    # Read-only registered mobile information
    mobile_box = ctk.CTkFrame(
        card,
        fg_color="#F3F6FC",
        corner_radius=9,
        border_width=1,
        border_color=BORDER
    )
    mobile_box.pack(fill="x", padx=24, pady=(0, 16))

    mobile_text = ctk.CTkFrame(
        mobile_box,
        fg_color="transparent"
    )
    mobile_text.pack(
        side="left",
        fill="x",
        expand=True,
        padx=12,
        pady=9
    )

    ctk.CTkLabel(
        mobile_text,
        text="REGISTERED MOBILE",
        font=("Segoe UI", 9, "bold"),
        text_color=MUTED
    ).pack(anchor="w")

    ctk.CTkLabel(
        mobile_text,
        text=profile.get("mobile") or "Not available",
        font=("Segoe UI", 12, "bold"),
        text_color=NAVY
    ).pack(anchor="w", pady=(2, 0))

    ctk.CTkLabel(
        mobile_box,
        text="OTP REQUIRED TO CHANGE",
        font=("Segoe UI", 8, "bold"),
        text_color=BLUE,
        wraplength=115,
        justify="center"
    ).pack(side="right", padx=10)

    # Bottom action buttons
    actions = ctk.CTkFrame(card, fg_color="transparent")
    actions.pack(fill="x", padx=24, pady=(0, 20))

    def save_profile():
        full_name = name_entry.get().strip()
        username = username_entry.get().strip()
        photo_path = selected_photo["path"]

        try:
            if photo_path and os.path.isfile(photo_path):
                source_path = os.path.abspath(photo_path)
                existing_path = profile.get("profile_photo")

                if source_path != existing_path:
                    photo_folder = os.path.join(
                        os.path.dirname(os.path.abspath(__file__)),
                        "assets",
                        "admin_profile"
                    )
                    os.makedirs(photo_folder, exist_ok=True)

                    extension = os.path.splitext(photo_path)[1].lower()
                    if extension not in (
                        ".png", ".jpg", ".jpeg", ".webp"
                    ):
                        raise ValueError(
                            "Choose a PNG, JPG, JPEG or WEBP image."
                        )

                    destination = os.path.join(
                        photo_folder,
                        f"admin_{current_admin['id']}{extension}"
                    )

                    if os.path.abspath(destination) != source_path:
                        shutil.copy2(photo_path, destination)

                    photo_path = destination

            updated_profile = update_admin_profile(
                admin_id=current_admin["id"],
                full_name=full_name,
                username=username,
                profile_photo=photo_path
            )

            current_admin.update(updated_profile)
            refresh_admin_badge()

            messagebox.showinfo(
                "Profile Updated",
                "Your admin profile has been updated successfully!",
                parent=profile_window
            )
            profile_window.destroy()

        except Exception as error:
            messagebox.showerror(
                "Unable to Save",
                str(error),
                parent=profile_window
            )

    ctk.CTkButton(
        actions,
        text="Cancel",
        height=42,
        width=110,
        corner_radius=9,
        fg_color="#EEF2F8",
        hover_color="#E0E7F1",
        text_color=NAVY,
        font=("Segoe UI", 12, "bold"),
        command=profile_window.destroy
    ).pack(side="left")

    ctk.CTkButton(
        actions,
        text="Save Changes",
        height=42,
        corner_radius=9,
        fg_color=BLUE,
        hover_color=BLUE_HOVER,
        text_color=WHITE,
        font=("Segoe UI", 12, "bold"),
        command=save_profile
    ).pack(side="right", fill="x", expand=True, padx=(12, 0))


# Make the whole badge clickable
for widget in (admin_badge, admin_icon, admin_icon_label,
               admin_name_label, admin_arrow_label):
    widget.bind("<Button-1>", lambda event: open_admin_profile())


# =========================================================
# PAGE AREA AND NAVIGATION
# =========================================================

page = ctk.CTkFrame(content, fg_color="transparent")
page.pack(fill="both", expand=True)

pages = {}
nav_buttons = {}


navigation_items = [
    ("Dashboard", "⌂"),
    ("Books", "▤"),
    ("Members", "♙"),
    ("Issue / Return", "⇄"),
    ("History", "◷"),
]


def show_page(name):
    if name != "Dashboard" and name not in pages:
        messagebox.showinfo("Sign In Required", "Please sign in to open library modules.")
        return

    for frame in pages.values():
        frame.pack_forget()

    if name == "Dashboard":
        refresh_dashboard()
    elif name == "Issue / Return" and name in pages:
        if hasattr(pages[name], "refresh_data"):
            pages[name].refresh_data()

    pages[name].pack(fill="both", expand=True)
    heading.configure(text=name)

    for page_name, button in nav_buttons.items():
        if page_name == name:
            button.configure(
                fg_color=BLUE,
                hover_color=BLUE_HOVER,
                text_color=WHITE
            )
        else:
            button.configure(
                fg_color="transparent",
                hover_color=NAVY_LIGHT,
                text_color="#C2CEE2"
            )


for name, symbol in navigation_items:
    button = ctk.CTkButton(
        sidebar,
        text=f"   {symbol}     {name}",
        anchor="w",
        height=43,
        corner_radius=10,
        font=("Segoe UI", 12, "bold" if name == "Dashboard" else "normal"),
        text_color=WHITE if name == "Dashboard" else "#C2CEE2",
        fg_color=BLUE if name == "Dashboard" else "transparent",
        hover_color=BLUE_HOVER if name == "Dashboard" else NAVY_LIGHT,
        command=lambda n=name: show_page(n)
    )
    button.pack(fill="x", padx=13, pady=3)
    nav_buttons[name] = button


# =========================================================
# DATA VISUALIZATION SIDEBAR BUTTON
# =========================================================

visualization_button = ctk.CTkButton(
    sidebar,
    text="   ▥     Data Visualization",
    anchor="w",
    height=43,
    corner_radius=10,
    font=("Segoe UI", 12),
    text_color="#C2CEE2",
    fg_color="transparent",
    hover_color=NAVY_LIGHT,
    command=lambda: show_page("Data Visualization")
)

visualization_button.pack(
    side="bottom",
    fill="x",
    padx=13,
    pady=(3, 95)
)

nav_buttons["Data Visualization"] = visualization_button


# =========================================================
# SIDEBAR FOOTER
# =========================================================

sidebar_footer = ctk.CTkFrame(
    sidebar,
    fg_color=NAVY_LIGHT,
    corner_radius=12
)
sidebar_footer.pack(side="bottom", fill="x", padx=13, pady=14)

ctk.CTkLabel(
    sidebar_footer,
    text="●  SYSTEM STATUS",
    font=("Segoe UI", 10, "bold"),
    text_color="#5EE0B5"
).pack(anchor="w", padx=13, pady=(10, 3))

ctk.CTkLabel(
    sidebar_footer,
    text="LibraryPro Desktop",
    font=("Segoe UI", 11),
    text_color="#C2CEE2"
).pack(anchor="w", padx=13, pady=(0, 10))


# =========================================================
# DASHBOARD PAGE
# =========================================================

dashboard = ctk.CTkFrame(page, fg_color="transparent")
pages["Dashboard"] = dashboard

welcome = ctk.CTkFrame(
    dashboard,
    fg_color=NAVY,
    corner_radius=15
)
welcome.pack(fill="x", pady=(0, 10))

welcome_text = ctk.CTkFrame(welcome, fg_color="transparent")
welcome_text.pack(
    side="left",
    fill="x",
    expand=True,
    padx=20,
    pady=10
)

ctk.CTkLabel(
    welcome_text,
    text="Welcome back, Administrator!",
    font=("Segoe UI", 18, "bold"),
    text_color=WHITE
).pack(anchor="w")

ctk.CTkLabel(
    welcome_text,
    text="Your library overview, all in one place.",
    font=("Segoe UI", 11),
    text_color="#B8C8E5"
).pack(anchor="w", pady=(2, 0))

welcome_mark = ctk.CTkFrame(
    welcome,
    width=50,
    height=50,
    corner_radius=14,
    fg_color=NAVY_LIGHT
)
welcome_mark.pack(side="right", padx=17, pady=8)
welcome_mark.pack_propagate(False)

ctk.CTkLabel(
    welcome_mark,
    text="LP",
    font=("Segoe UI", 19, "bold"),
    text_color="#8AB4FF"
).pack(expand=True)

stats_heading = ctk.CTkLabel(
    dashboard,
    text="LIBRARY OVERVIEW",
    font=("Segoe UI", 10, "bold"),
    text_color=MUTED
)
stats_heading.pack(anchor="w", pady=(0, 7))

cards = ctk.CTkFrame(dashboard, fg_color="transparent")
cards.pack(fill="x", pady=(0, 10))

for col in range(4):
    cards.grid_columnconfigure(col, weight=1, uniform="overview_cards")

stat_values = {}
dashboard_stats = {}  # Loaded after an admin signs in

stats = [
    ("Total Books", str(dashboard_stats.get("total_books", 0)), BLUE, "📚"),
    ("Members", str(dashboard_stats.get("total_members", 0)), GREEN, "👥"),
    ("Books Issued", str(dashboard_stats.get("books_issued", 0)), PURPLE, "📖"),
    ("Overdue Books", str(dashboard_stats.get("overdue_books", 0)), RED, "⏰"),
]

for i, (title, value, color, symbol) in enumerate(stats):
    card = ctk.CTkFrame(
        cards,
        fg_color=WHITE,
        corner_radius=12,
        border_width=1,
        border_color=BORDER,
        height=75
    )
    card.grid(row=0, column=i, padx=5, pady=3, sticky="nsew")
    card.grid_propagate(False)

    ctk.CTkFrame(
        card,
        height=4,
        fg_color=color,
        corner_radius=3
    ).pack(fill="x", padx=12, pady=(9, 0))

    top_row = ctk.CTkFrame(card, fg_color="transparent")
    top_row.pack(fill="x", padx=12, pady=(9, 0))

    icon_box = ctk.CTkFrame(
        top_row,
        width=34,
        height=34,
        corner_radius=10,
        fg_color="#F0F4FF"
    )
    icon_box.pack(side="left")
    icon_box.pack_propagate(False)

    ctk.CTkLabel(
        icon_box,
        text=symbol,
        font=("Segoe UI Emoji", 18),
        text_color=color
    ).pack(expand=True)

    ctk.CTkLabel(
        top_row,
        text=title,
        font=("Segoe UI", 11, "bold"),
        text_color=MUTED
    ).pack(side="left", padx=(8, 0))

    number = ctk.CTkLabel(
        card,
        text=value,
        font=("Segoe UI", 23, "bold"),
        text_color=TEXT
    )
    number.pack(anchor="w", padx=14, pady=(5, 7))
    stat_values[title] = number


# =========================================================
# RECENT ACTIVITY
# =========================================================

activity = ctk.CTkFrame(
    dashboard,
    fg_color=WHITE,
    corner_radius=14,
    border_width=1,
    border_color=BORDER
)
activity.pack(fill="both", expand=True, padx=4, pady=(0, 2))

activity_header = ctk.CTkFrame(activity, fg_color="transparent")
activity_header.pack(fill="x", padx=15, pady=(9, 5))

activity_title_area = ctk.CTkFrame(
    activity_header,
    fg_color="transparent"
)
activity_title_area.pack(side="left", fill="x", expand=True)

ctk.CTkLabel(
    activity_title_area,
    text="Recent Activity",
    font=("Segoe UI", 15, "bold"),
    text_color=TEXT
).pack(anchor="w")

ctk.CTkLabel(
    activity_title_area,
    text="Latest book issue and return records",
    font=("Segoe UI", 10),
    text_color=MUTED
).pack(anchor="w", pady=(1, 0))

ctk.CTkLabel(
    activity_header,
    text="● LIVE RECORDS",
    font=("Segoe UI", 9, "bold"),
    text_color=GREEN,
    fg_color="#E8FAF4",
    corner_radius=6,
    padx=8,
    pady=4
).pack(side="right", anchor="center")

activity_list = ctk.CTkScrollableFrame(
    activity,
    fg_color="#F7F9FD",
    corner_radius=9,
    scrollbar_button_color="#C8D5E8",
    scrollbar_button_hover_color=BLUE
)
activity_list.pack(fill="both", expand=True, padx=12, pady=(0, 8))


def populate_activity(records):
    for widget in activity_list.winfo_children():
        widget.destroy()

    if not records:
        ctk.CTkLabel(
            activity_list,
            text="No transactions found yet.",
            font=("Segoe UI", 11),
            text_color=MUTED
        ).pack(pady=5)
        return

    for index, record in enumerate(records):
        row_bg = WHITE if index % 2 == 0 else "#F1F5FB"

        row = ctk.CTkFrame(
            activity_list,
            fg_color=row_bg,
            corner_radius=5,
            border_width=1,
            border_color="#E9EEF6",
            height=44
        )
        row.pack(fill="x", padx=3, pady=1)
        row.pack_propagate(False)

        ctk.CTkLabel(
            row,
            text=f'#{record["transaction_id"]}',
            font=("Segoe UI", 9, "bold"),
            text_color=BLUE,
            width=35,
            height=20
        ).pack(side="left", padx=(5, 3), pady=0)

        details = ctk.CTkFrame(
            row,
            fg_color="transparent",
            height=38
        )
        details.pack(
            side="left",
            fill="both",
            expand=True,
            padx=2,
            pady=0
        )
        details.pack_propagate(False)

        ctk.CTkLabel(
            details,
            text=str(record["book_title"]),
            font=("Segoe UI", 10, "bold"),
            text_color=TEXT,
            anchor="w",
            height=19
        ).pack(fill="x", pady=0)

        ctk.CTkLabel(
            details,
            text=f'Member: {record["member_name"]}',
            font=("Segoe UI", 9),
            text_color=MUTED,
            anchor="w",
            height=17
        ).pack(fill="x", pady=0)

        dates = ctk.CTkFrame(
            row,
            fg_color="transparent",
            width=125,
            height=38
        )
        dates.pack(side="right", padx=3, pady=0)
        dates.pack_propagate(False)

        ctk.CTkLabel(
            dates,
            text=f'Issue: {record["issue_date"]}',
            font=("Segoe UI", 9),
            text_color=MUTED,
            anchor="w",
            height=19
        ).pack(fill="x", pady=0)

        ctk.CTkLabel(
            dates,
            text=f'Due: {record["due_date"]}',
            font=("Segoe UI", 9),
            text_color=MUTED,
            anchor="w",
            height=17
        ).pack(fill="x", pady=0)

        status = str(record["status"])
        status_lower = status.lower()

        if "overdue" in status_lower:
            status_color, status_bg = RED, "#FDECEC"
        elif "return" in status_lower:
            status_color, status_bg = GREEN, "#E8FAF4"
        else:
            status_color, status_bg = BLUE, "#EAF1FF"

        ctk.CTkLabel(
            row,
            text=status.upper(),
            font=("Segoe UI", 8, "bold"),
            text_color=status_color,
            fg_color=status_bg,
            corner_radius=4,
            padx=5,
            pady=1,
            height=20
        ).pack(side="right", padx=(2, 5), pady=0)


populate_activity([])


# =========================================================
# REFRESH DASHBOARD - ALWAYS FILTER BY ACTIVE ADMIN
# =========================================================

def refresh_dashboard():
    admin_id = current_admin.get("id")
    if not admin_id:
        dashboard_stats = {}
        recent_activity = []
    else:
        dashboard_stats = get_dashboard_stats(admin_id) or {}
        recent_activity = get_recent_activity(admin_id, 8) or []

    stat_values["Total Books"].configure(text=str(dashboard_stats.get("total_books", 0)))
    stat_values["Members"].configure(text=str(dashboard_stats.get("total_members", 0)))
    stat_values["Books Issued"].configure(text=str(dashboard_stats.get("books_issued", 0)))
    stat_values["Overdue Books"].configure(text=str(dashboard_stats.get("overdue_books", 0)))
    populate_activity(recent_activity)


# =========================================================
# ADMIN-SCOPED PAGE CREATION
# All data pages receive the authenticated admin ID.
# =========================================================

def build_admin_pages(admin_id):
    """Build fresh page instances for one authenticated admin."""
    if not admin_id:
        raise ValueError("Cannot build library pages without an admin ID.")

    for name in ("Books", "Members", "Issue / Return", "History", "Data Visualization"):
        old_page = pages.pop(name, None)
        if old_page is not None:
            try:
                old_page.pack_forget()
                old_page.destroy()
            except Exception:
                pass

    pages["Books"] = BooksPage(page, admin_id)
    pages["Members"] = MembersPage(page, admin_id)
    pages["Issue / Return"] = IssueReturnPage(page, admin_id)
    pages["History"] = HistoryPage(page, admin_id)
    pages["Data Visualization"] = VisualizationPage(page, admin_id)


# Prepare dashboard while the root window is hidden.
show_page("Dashboard")


# =========================================================
# LIBRARYPRO - MYSQL ADMIN REGISTRATION / LOGIN
# =========================================================

# Create only the new admin tables; preserve library tables.
ensure_admin_tables()

login_window = ctk.CTkToplevel(app)
login_window.title("LibraryPro | Admin Access")
login_window.geometry("950x590")
login_window.resizable(False, False)
login_window.configure(fg_color=WHITE)
login_window.protocol("WM_DELETE_WINDOW", app.destroy)

login_window.update_idletasks()
screen_w = login_window.winfo_screenwidth()
screen_h = login_window.winfo_screenheight()
x = max(0, (screen_w - 950) // 2)
y = max(0, (screen_h - 590) // 2)
login_window.geometry(f"950x590+{x}+{y}")

login_window.grid_columnconfigure(0, weight=1, uniform="login")
login_window.grid_columnconfigure(1, weight=1, uniform="login")
login_window.grid_rowconfigure(0, weight=1)

# Left branding panel
left_panel = ctk.CTkFrame(
    login_window, fg_color=NAVY, corner_radius=0
)
left_panel.grid(row=0, column=0, sticky="nsew")

ctk.CTkLabel(
    left_panel,
    text="L",
    width=55,
    height=55,
    corner_radius=15,
    fg_color=BLUE,
    text_color=WHITE,
    font=("Segoe UI", 31, "bold"),
).pack(anchor="w", padx=38, pady=(55, 15))

ctk.CTkLabel(
    left_panel,
    text="LibraryPro",
    font=("Segoe UI", 30, "bold"),
    text_color=WHITE,
).pack(anchor="w", padx=38)

ctk.CTkLabel(
    left_panel,
    text="SMART LIBRARY MANAGEMENT",
    font=("Segoe UI", 10, "bold"),
    text_color="#8AB4FF",
).pack(anchor="w", padx=40, pady=(4, 0))

ctk.CTkFrame(
    left_panel, width=55, height=4,
    fg_color=BLUE, corner_radius=2
).pack(anchor="w", padx=40, pady=(35, 20))

ctk.CTkLabel(
    left_panel,
    text="Your Knowledge,\nYour Library.",
    font=("Segoe UI", 27, "bold"),
    text_color=WHITE,
    justify="left",
).pack(anchor="w", padx=38)

ctk.CTkLabel(
    left_panel,
    text="Manage books, members\nand library records securely.",
    font=("Segoe UI", 12),
    text_color="#D4DEEF",
    justify="left",
).pack(anchor="w", padx=40, pady=(14, 0))

ctk.CTkLabel(
    left_panel,
    text="PRIVATE ADMIN ACCESS  •  LIBRARYPRO",
    font=("Segoe UI", 9, "bold"),
    text_color="#B5C5DF",
).pack(side="bottom", anchor="w", padx=38, pady=26)

# Right form panel
right_panel = ctk.CTkFrame(
    login_window, fg_color=WHITE, corner_radius=0
)
right_panel.grid(row=0, column=1, sticky="nsew")

form = ctk.CTkScrollableFrame(
    right_panel, fg_color=WHITE, corner_radius=0
)
form.pack(fill="both", expand=True, padx=35, pady=25)

pending_registration = {}


def clear_form():
    for widget in form.winfo_children():
        widget.destroy()


def add_field(parent, label_text, placeholder, show=None):
    ctk.CTkLabel(
        parent,
        text=label_text,
        font=("Segoe UI", 11, "bold"),
        text_color="#334155",
    ).pack(anchor="w", pady=(0, 5))

    options = {}
    if show:
        options["show"] = show

    entry = ctk.CTkEntry(
        parent,
        height=39,
        corner_radius=9,
        border_width=1,
        border_color="#DCE4F0",
        fg_color="#F8FAFD",
        text_color=TEXT,
        placeholder_text=placeholder,
        font=("Segoe UI", 12),
        **options,
    )
    entry.pack(fill="x", pady=(0, 10))
    return entry


def show_heading(title, subtitle):
    ctk.CTkLabel(
        form,
        text="ADMINISTRATOR",
        font=("Segoe UI", 10, "bold"),
        text_color=BLUE,
    ).pack(anchor="w", pady=(0, 6))

    ctk.CTkLabel(
        form,
        text=title,
        font=("Segoe UI", 25, "bold"),
        text_color=TEXT,
    ).pack(anchor="w")

    ctk.CTkLabel(
        form,
        text=subtitle,
        font=("Segoe UI", 11),
        text_color=MUTED,
        wraplength=370,
        justify="left",
    ).pack(anchor="w", pady=(4, 14))


def open_dashboard():
    try:
        login_window.grab_release()
    except Exception:
        pass

    login_window.destroy()
    app.deiconify()
    app.lift()


def show_login():
    clear_form()
    show_heading(
        "Welcome back",
        "Sign in to access your library dashboard.",
    )

    username_entry = add_field(
        form, "Admin Username", "Enter your username"
    )
    password_entry = add_field(
        form, "Password", "Enter your password", show="*"
    )

    def do_login():
        username = username_entry.get().strip()
        password = password_entry.get()

        if not username or not password:
            messagebox.showwarning(
                "Missing Details",
                "Enter your username and password.",
                parent=login_window,
            )
            return

        try:
            admin = authenticate_admin(username, password)

            if admin:
                current_admin.clear()
                current_admin.update(admin)

                admin_id = current_admin.get("id")
                if not admin_id:
                    messagebox.showerror(
                        "Login Error",
                        "The authenticated admin record has no ID. Please check admin_service.authenticate_admin().",
                        parent=login_window,
                    )
                    current_admin.clear()
                    return

                try:
                    build_admin_pages(admin_id)
                    refresh_admin_badge()
                    refresh_dashboard()
                    open_dashboard()
                except Exception as error:
                    current_admin.clear()
                    messagebox.showerror(
                        "Library Setup Error",
                        "Could not load admin-specific library pages. Make sure every page constructor accepts admin_id and every service query filters by admin_id.\n\n"
                        f"Details: {error}",
                        parent=login_window,
                    )
            else:
                messagebox.showerror(
                    "Access Denied",
                    "Incorrect username or password.",
                    parent=login_window,
                )

        except Exception as error:
            messagebox.showerror(
                "Login Error",
                f"Could not verify login:\n{error}",
                parent=login_window,
            )

    ctk.CTkButton(
        form,
        text="SIGN IN TO LIBRARY",
        height=43,
        corner_radius=9,
        fg_color=BLUE,
        hover_color=BLUE_HOVER,
        font=("Segoe UI", 12, "bold"),
        command=do_login,
    ).pack(fill="x", pady=(4, 10))

    ctk.CTkLabel(
        form,
        text="Protected MySQL admin access",
        font=("Segoe UI", 10),
        text_color="#94A3B8",
    ).pack(pady=5)

    password_entry.bind(
        "<Return>", lambda event: do_login()
    )
    username_entry.focus_set()


def show_otp_verification():
    clear_form()
    show_heading(
        "Verify mobile",
        "Enter the 6-digit development OTP to finish registration.",
    )

    ctk.CTkLabel(
        form,
        text=f"Mobile: +91 {pending_registration['mobile']}",
        font=("Segoe UI", 11, "bold"),
        text_color=TEXT,
    ).pack(anchor="w", pady=(0, 12))

    otp_entry = add_field(
        form, "Verification OTP", "Enter 6-digit OTP"
    )

    def verify():
        otp = otp_entry.get().strip()

        try:
            data = pending_registration

            verify_registration_otp(
                data["full_name"],
                data["username"],
                data["mobile"],
                data["password"],
                otp,
            )

            pending_registration.clear()

            messagebox.showinfo(
                "Registration Successful",
                "Admin account created successfully. Please sign in.",
                parent=login_window,
            )
            show_login()

        except ValueError as error:
            messagebox.showerror(
                "Verification Failed",
                str(error),
                parent=login_window,
            )
        except Exception as error:
            messagebox.showerror(
                "Registration Error",
                f"Could not complete registration:\n{error}",
                parent=login_window,
            )

    ctk.CTkButton(
        form,
        text="VERIFY OTP & CREATE ACCOUNT",
        height=43,
        corner_radius=9,
        fg_color=BLUE,
        hover_color=BLUE_HOVER,
        font=("Segoe UI", 11, "bold"),
        command=verify,
    ).pack(fill="x", pady=(4, 10))

    ctk.CTkButton(
        form,
        text="BACK TO REGISTRATION",
        height=36,
        fg_color="#EAF1FF",
        hover_color="#DCE8FF",
        text_color=NAVY,
        command=show_registration,
    ).pack(fill="x", pady=4)

    otp_entry.focus_set()


def show_registration():
    clear_form()
    show_heading(
        "Create admin account",
        "Register the single administrator for your library.",
    )

    name_entry = add_field(
        form, "Full Name", "Enter your full name"
    )
    username_entry = add_field(
        form, "Admin Username", "At least 3 characters"
    )
    mobile_entry = add_field(
        form, "Mobile Number", "10-digit Indian mobile number"
    )
    password_entry = add_field(
        form, "Password", "At least 8 characters", show="*"
    )
    confirm_entry = add_field(
        form, "Confirm Password", "Re-enter your password", show="*"
    )

    def send_otp():
        full_name = name_entry.get().strip()
        username = username_entry.get().strip()
        mobile = mobile_entry.get().strip()
        password = password_entry.get()
        confirm = confirm_entry.get()

        if not all([full_name, username, mobile, password, confirm]):
            messagebox.showwarning(
                "Missing Details",
                "Please fill in every field.",
                parent=login_window,
            )
            return

        if username[0].isdigit() or any(c.isspace() for c in username):
            messagebox.showwarning(
                "Invalid Username",
                "Username cannot start with a number or contain spaces.",
                parent=login_window,
            )
            return

        if password != confirm:
            messagebox.showerror(
                "Password Mismatch",
                "Both passwords must match.",
                parent=login_window,
            )
            return

        if os.getenv(
            "LIBRARYPRO_DEV_OTP", "false"
        ).lower() != "true":
            messagebox.showwarning(
                "SMS Not Configured",
                "Real SMS delivery is not configured yet. "
                "For local testing only, enable development OTP mode. "
                "Do not use this mode in production.",
                parent=login_window,
            )
            return

        try:
            result = request_registration_otp(
                full_name, username, mobile, password
            )

            pending_registration.update({
                "full_name": full_name,
                "username": username,
                "mobile": mobile,
                "password": password,
            })

            if result.get("status") == "development":
                messagebox.showinfo(
                    "Development OTP",
                    "Local testing only — no SMS was sent.\n\n"
                    f"Your test OTP is: {result['dev_otp']}",
                    parent=login_window,
                )
                show_otp_verification()

        except ValueError as error:
            messagebox.showerror(
                "Registration Error",
                str(error),
                parent=login_window,
            )
        except Exception as error:
            messagebox.showerror(
                "OTP Error",
                str(error),
                parent=login_window,
            )

    ctk.CTkButton(
        form,
        text="REQUEST VERIFICATION OTP",
        height=43,
        corner_radius=9,
        fg_color=BLUE,
        hover_color=BLUE_HOVER,
        font=("Segoe UI", 11, "bold"),
        command=send_otp,
    ).pack(fill="x", pady=(4, 10))


# Initialize the first-run flow from MySQL, not JSON.
try:
    if admin_exists():
        show_login()
    else:
        show_registration()
except Exception as error:
    messagebox.showerror(
        "Database Error",
        "Could not initialize admin registration.\n\n"
        f"{error}",
        parent=login_window,
    )
    login_window.destroy()
    app.destroy()

login_window.transient(app)
login_window.grab_set()
login_window.lift()

app.mainloop()
