
import customtkinter as ctk
from tkinter import messagebox

from database.connection import get_connection
from database.history_service import ensure_history_tables

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


# =========================================================
# LIBRARYPRO - PROFESSIONAL DATA VISUALIZATION DASHBOARD
# =========================================================

BG = "#F3F6FC"
WHITE = "#FFFFFF"
TEXT = "#172033"
MUTED = "#718096"
BLUE = "#3478F6"
BORDER = "#E5EAF3"

PALETTE = [
    "#3478F6",
    "#10B981",
    "#F59E0B",
    "#8B5CF6",
    "#EC4899",
    "#06B6D4",
    "#F97316",
    "#64748B",
    "#84CC16",
    "#EF4444",
]


class VisualizationPage(ctk.CTkFrame):

    def __init__(self, master, admin_id):
        super().__init__(master, fg_color=BG)
        self.admin_id = admin_id

        self.canvases = []
        self.last_data = None
    
        self.build_ui()
        self.refresh_data()
    
        # Automatic database refresh every 5 seconds
        self.after(5000, self.auto_refresh)

    # =====================================================
    # MAIN UI
    # =====================================================

    def build_ui(self):

        self.grid_columnconfigure(0, weight=1)

        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=0)
        self.grid_rowconfigure(2, weight=1)
        self.grid_rowconfigure(3, weight=0)

        # Header
        header = ctk.CTkFrame(
            self,
            fg_color="transparent",
            height=10
        )
        header.grid(
            row=0, column=0,
            sticky="new",
            padx=18, 
            pady=(0, 0)
        )
        header.grid_propagate(False)
        header.grid_columnconfigure(0, weight=1)

        title_area = ctk.CTkFrame(
            header,
            fg_color="transparent"
        )
        title_area.grid(row=0, column=0, sticky="w")

        # ctk.CTkLabel(
        #     title_area,
        #     text="Data Visualization",
        #     font=("Segoe UI", 25, "bold"),
        #     text_color=TEXT
        # ).pack(anchor="w")

        # ctk.CTkLabel(
        #     title_area,
        #     text="Library performance • Inventory • Activity",
        #     font=("Segoe UI", 11),
        #     text_color=MUTED
        # ).pack(anchor="w", pady=(2, 0))

        ctk.CTkButton(
            header,
            text="↻  Refresh Data",
            width=145,
            height=37,
            corner_radius=9,
            font=("Segoe UI", 12, "bold"),
            fg_color=BLUE,
            hover_color="#245FD1",
            command=self.refresh_data
        ).grid(row=0, column=1, sticky="e", padx=(10, 0))

        # Summary cards
        self.summary = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        self.summary.grid(
            row=1, column=0,
            sticky="new",
            padx=13, pady=(0, 2)
        )
        for i in range(4):
            self.summary.grid_columnconfigure(
                i, weight=1, uniform="summary"
            )

        
        card_data = [
            ("BOOK TITLES", "titles", "#3478F6", "#EFF6FF", "▤"),
            ("TOTAL COPIES", "copies", "#8B5CF6", "#F3EFFF", "▦"),
            ("AVAILABLE", "available", "#059669", "#ECFDF5", "✓"),
            ("ACTIVE MEMBERS", "members", "#D97706", "#FFF7E6", "♙"),
        ]

        self.summary_values = {}

        for i, (label, key, accent, tint, symbol) in enumerate(card_data):

            card = ctk.CTkFrame(
                self.summary,
                fg_color=WHITE,
                corner_radius=11,
                border_width=1,
                border_color=BORDER,
                height=76
            )
            card.grid(
                row=0, column=i,
                sticky="ew",
                padx=4, pady=2
            )
            card.grid_propagate(False)

            # Small colored icon badge
            icon_box = ctk.CTkFrame(
                card,
                fg_color=tint,
                corner_radius=9,
                width=38,
                height=38
            )
            icon_box.pack(
                side="left",
                padx=(10, 9),
                pady=8
            )
            icon_box.pack_propagate(False)

            ctk.CTkLabel(
                icon_box,
                text=symbol,
                font=("Segoe UI Symbol", 20, "bold"),
                text_color=accent
            ).place(relx=0.5, rely=0.5, anchor="center")

            # Card text and number
            content = ctk.CTkFrame(
                card,
                fg_color="transparent"
            )
            content.pack(
                side="left",
                fill="both",
                expand=True,
                pady=8,
                padx=(0, 5)
            )

            ctk.CTkLabel(
                content,
                text=label,
                font=("Segoe UI", 9, "bold"),
                text_color=MUTED
            ).pack(anchor="w", pady=(2, 0))

            value = ctk.CTkLabel(
                content,
                text="—",
                font=("Segoe UI", 21, "bold"),
                text_color=accent
            )
            value.pack(anchor="w", pady=(0, 0))

            self.summary_values[key] = value


        # Scrollable charts area
        self.chart_frame = ctk.CTkScrollableFrame(
            self,
            fg_color=BG,
            corner_radius=0
        )
        self.chart_frame.grid(
            row=2, column=0,
            sticky="nsew",
            padx=12, pady=(0, 0)
        )

        self.chart_frame.grid_columnconfigure(
            0, weight=1, uniform="charts"
        )
        self.chart_frame.grid_columnconfigure(
            1, weight=1, uniform="charts"
        )

        self.status_label = ctk.CTkLabel(
            self,
            text="Ready",
            font=("Segoe UI", 10),
            text_color=MUTED
        )
        self.status_label.grid(
            row=3, column=0,
            sticky="w",
            padx=19, pady=(2, 6)
        )

    # =====================================================
    # LOAD DATA FROM MYSQL
    # =====================================================

    def auto_refresh(self):
    
        if not self.winfo_exists():
            return
    
        # Refresh only when Data Visualization page is visible
        if self.winfo_viewable():
            self.refresh_data(show_error=False)
    
        # Check again after 5 seconds
        self.after(5000, self.auto_refresh)

    def refresh_data(self, show_error=True):

        connection = None
        cursor = None

        self.status_label.configure(
            text="Loading latest database records..."
        )

        try:
            connection = get_connection()

            if not connection:
                raise RuntimeError(
                    "MySQL connection failed. Check database settings."
                )

            cursor = connection.cursor(dictionary=True)

            # Book summary
            cursor.execute("""
                SELECT
                    COUNT(*) AS titles,
                    COALESCE(SUM(total_copies), 0) AS copies,
                    COALESCE(SUM(available_copies), 0) AS available
                FROM books
                WHERE is_active = 1 AND admin_id = %s
            """, (self.admin_id,))
            book_stats = cursor.fetchone()

            # Active members
            cursor.execute("""
                SELECT COUNT(*) AS members
                FROM members
                WHERE is_active = 1 AND admin_id = %s
            """, (self.admin_id,))
            member_stats = cursor.fetchone()

            # Category-wise inventory
            cursor.execute("""
                SELECT
                    COALESCE(
                        NULLIF(TRIM(category), ''),
                        'Uncategorized'
                    ) AS label,
                    COALESCE(SUM(total_copies), 0) AS amount
                FROM books
                WHERE is_active = 1 AND admin_id = %s
                GROUP BY COALESCE(
                    NULLIF(TRIM(category), ''),
                    'Uncategorized'
                )
                ORDER BY amount DESC
            """, (self.admin_id,))
            categories = cursor.fetchall()

            # Top authors
            cursor.execute("""
                SELECT
                    COALESCE(NULLIF(TRIM(author), ''), 'Unknown') AS label,
                    COUNT(*) AS amount
                FROM books
                WHERE is_active = 1 AND admin_id = %s
                GROUP BY COALESCE(NULLIF(TRIM(author), ''), 'Unknown')
                ORDER BY amount DESC, label
                LIMIT 8
            """, (self.admin_id,))
            authors = cursor.fetchall()

            # Department-wise members
            cursor.execute("""
                SELECT
                    COALESCE(
                        NULLIF(TRIM(department), ''),
                        'Unspecified'
                    ) AS label,
                    COUNT(*) AS amount
                FROM members
                WHERE is_active = 1 AND admin_id = %s
                GROUP BY COALESCE(
                    NULLIF(TRIM(department), ''),
                    'Unspecified'
                )
                ORDER BY amount DESC
                LIMIT 10
            """, (self.admin_id,))
            departments = cursor.fetchall()

            # Transaction statuses
            cursor.execute("""
                SELECT
                    COALESCE(status, 'Unknown') AS label,
                    COUNT(*) AS amount
                FROM transactions
                WHERE admin_id = %s
                GROUP BY status
                ORDER BY amount DESC
            """, (self.admin_id,))
            statuses = cursor.fetchall()

            # Monthly issues
            cursor.execute("""
                SELECT
                    DATE_FORMAT(issue_date, '%Y-%m') AS month,
                    COUNT(*) AS amount
                FROM transactions
                WHERE issue_date IS NOT NULL
                  AND admin_id = %s
                GROUP BY DATE_FORMAT(issue_date, '%Y-%m')
                ORDER BY month DESC
                LIMIT 6
            """, (self.admin_id,))
            monthly = list(reversed(cursor.fetchall()))

            # Fine and overdue summary
            cursor.execute("""
                SELECT
                    COALESCE(SUM(fine_amount), 0) AS total_fines,
                    COALESCE(SUM(
                        CASE
                            WHEN status = 'Issued'
                             AND due_date < CURDATE()
                            THEN 1 ELSE 0
                        END
                    ), 0) AS overdue
                FROM transactions
                WHERE admin_id = %s
            """, (self.admin_id,))
            fine_stats = cursor.fetchone()

            # History activity
            ensure_history_tables(cursor)

            cursor.execute("""
                SELECT action, COUNT(*) AS amount
                FROM book_history
                WHERE admin_id = %s
                GROUP BY action
                ORDER BY action
            """, (self.admin_id,))
            book_history = cursor.fetchall()

            cursor.execute("""
                SELECT action, COUNT(*) AS amount
                FROM member_history
                WHERE admin_id = %s
                GROUP BY action
                ORDER BY action
            """, (self.admin_id,))
            member_history = cursor.fetchall()

            total_copies = int(book_stats["copies"] or 0)
            available = int(book_stats["available"] or 0)

            data = {
                "book_stats": book_stats,
                "member_stats": member_stats,
                "categories": categories,
                "authors": authors,
                "departments": departments,
                "statuses": statuses,
                "monthly": monthly,
                "total_copies": total_copies,
                "available": available,
                "issued": max(0, total_copies - available),
                "fine_stats": fine_stats,
                "book_history": book_history,
                "member_history": member_history,
            }

        except Exception as error:

         self.status_label.configure(
             text=f"Live refresh failed: {error}"
         )
     
         # Show popup only for manual refresh
         if show_error:
             messagebox.showerror(
                 "Visualization Error",
                 str(error),
                 parent=self.winfo_toplevel()
             )
     
         return
     
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

        # Redraw charts only when actual database data changes
        if data != self.last_data:
        
            self.draw_dashboard(data)
            self.last_data = data
        
        else:
            self.status_label.configure(
                text="✓ Live sync active • No new changes."
            )
        
        self.draw_dashboard(data)

    # =====================================================
    # SUMMARY + CHART LAYOUT
    # =====================================================

    def draw_dashboard(self, data):

        # Remove old charts and release old canvas references
        for widget in self.chart_frame.winfo_children():
            widget.destroy()

        self.canvases.clear()

        stats = data["book_stats"]

        self.summary_values["titles"].configure(
            text=f'{int(stats["titles"] or 0):,}'
        )
        self.summary_values["copies"].configure(
            text=f'{int(stats["copies"] or 0):,}'
        )
        self.summary_values["available"].configure(
            text=f'{int(stats["available"] or 0):,}'
        )
        self.summary_values["members"].configure(
            text=f'{int(data["member_stats"]["members"] or 0):,}'
        )

        self.create_pie_card(
            0, 0,
            "Books by Category",
            "Distribution of total book copies",
            data["categories"]
        )

        inventory_rows = [
            {"label": "Available Copies", "amount": data["available"]},
            {"label": "Issued Copies", "amount": data["issued"]},
        ]

        self.create_pie_card(
            0, 1,
            "Inventory Overview",
            "Current physical copy distribution",
            inventory_rows
        )

        self.create_bar_card(
            1, 0,
            "Members by Department",
            "Active member distribution",
            data["departments"],
            "Members"
        )

        self.create_pie_card(
            1, 1,
            "Transaction Status",
            "All recorded issue and return transactions",
            data["statuses"]
        )

        self.create_bar_card(
            2, 0,
            "Top Authors",
            "Number of active book titles",
            data["authors"],
            "Titles"
        )

        self.create_line_card(
            2, 1,
            "Monthly Book Issues",
            "Latest six months with recorded activity",
            data["monthly"]
        )

        history = {}

        for row in data["book_history"]:
            label = "Books " + str(row["action"]).title()
            history[label] = int(row["amount"] or 0)

        for row in data["member_history"]:
            label = "Members " + str(row["action"]).title()
            history[label] = int(row["amount"] or 0)

        history_rows = [
            {"label": label, "amount": amount}
            for label, amount in history.items()
        ]

        history_rows.sort(
            key=lambda row: row["amount"],
            reverse=True
        )

        self.create_bar_card(
            3, 0,
            "History Activity",
            "Recorded changes to books and members",
            history_rows,
            "Actions"
        )

        self.create_fine_card(
            3, 1,
            "Fine & Overdue Overview",
            data["fine_stats"]
        )

        self.status_label.configure(
            text="✓ Analytics refreshed from MySQL successfully."
        )

    # =====================================================
    # CREATE A WHITE CHART CARD
    # =====================================================

    def create_chart_card(self, row, column, title, subtitle):

        card = ctk.CTkFrame(
            self.chart_frame,
            fg_color=WHITE,
            corner_radius=13,
            border_width=1,
            border_color=BORDER
        )
        card.grid(
            row=row, column=column,
            sticky="nsew",
            padx=5, pady=5
        )

        header = ctk.CTkFrame(
            card,
            fg_color="transparent"
        )
        header.pack(
            fill="x",
            padx=12, pady=(7, 0)
        )

        ctk.CTkLabel(
            header,
            text=title,
            font=("Segoe UI", 14, "bold"),
            text_color=TEXT
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text=subtitle,
            font=("Segoe UI", 10),
            text_color=MUTED
        ).pack(anchor="w", pady=(3, 0))

        plot_area = ctk.CTkFrame(
            card,
            fg_color="transparent",
            height=205
        )
        plot_area.pack(
            fill="both",
            expand=True,
            padx=6, pady=(2, 5)
        )
        plot_area.pack(
            fill="both",
            expand=True,
            padx=7, pady=(3, 9)
        )

        return plot_area

    # =====================================================
    # PIE CHART WITH COLOR DOT LEGEND ON THE RIGHT
    # =====================================================

    def create_pie_card(
        self, row, column, title, subtitle, rows
    ):

        plot_area = self.create_chart_card(
            row, column, title, subtitle
        )

        valid_rows = [
            item for item in rows
            if float(item["amount"] or 0) > 0
        ]

        fig = Figure(
            figsize=(6.2, 2.65),
            dpi=95,
            facecolor=WHITE
        )

        grid = fig.add_gridspec(
            1, 2,
            width_ratios=[1.05, 1.25],
            wspace=0.02
        )

        ax = fig.add_subplot(grid[0, 0])
        legend_ax = fig.add_subplot(grid[0, 1])

        ax.set_facecolor(WHITE)
        legend_ax.set_facecolor(WHITE)
        legend_ax.axis("off")

        ax.set_aspect("equal")

        if not valid_rows:
            ax.text(
                0.5, 0.5,
                "No data available",
                ha="center", va="center",
                color=MUTED,
                fontsize=10,
                transform=ax.transAxes
            )
            ax.axis("off")

            self.embed_figure(fig, plot_area)
            return

        labels = [str(item["label"]) for item in valid_rows]
        values = [
            float(item["amount"] or 0)
            for item in valid_rows
        ]

        colors = [
            PALETTE[i % len(PALETTE)]
            for i in range(len(values))
        ]

        wedges, _ = ax.pie(
            values,
            colors=colors,
            startangle=90,
            wedgeprops={
                "width": 0.38,
                "edgecolor": WHITE,
                "linewidth": 2
            }
        )

        total = sum(values)

        ax.text(
            0, 0.07,
            f"{total:,.0f}",
            ha="center", va="center",
            fontsize=17,
            fontweight="bold",
            color=TEXT
        )

        ax.text(
            0, -0.20,
            "TOTAL",
            ha="center", va="center",
            fontsize=8,
            color=MUTED
        )

        ax.axis("off")

        # Legend rows: colored dot + name + count + percentage
        max_rows = min(len(labels), 7)
        legend_ax.set_xlim(0, 1)
        legend_ax.set_ylim(0, max_rows + 0.65)

        for i in range(max_rows):

            y = max_rows - i - 0.15
            percentage = (
                values[i] / total * 100
                if total else 0
            )

            legend_ax.scatter(
                0.04, y,
                s=43,
                color=colors[i],
                marker="o"
            )

            legend_ax.text(
                0.12, y,
                self.shorten(labels[i], 17),
                va="center",
                fontsize=8.5,
                color=TEXT
            )

            legend_ax.text(
                0.98, y,
                f'{values[i]:,.0f}  ({percentage:.1f}%)',
                va="center",
                ha="right",
                fontsize=8,
                color=MUTED
            )

        if len(labels) > max_rows:
            legend_ax.text(
                0.04, 0.05,
                f"+ {len(labels) - max_rows} more categories",
                fontsize=8,
                color=MUTED
            )

        legend_ax.axis("off")

        fig.subplots_adjust(
            left=0.02,
            right=0.99,
            top=0.94,
            bottom=0.05
        )

        self.embed_figure(fig, plot_area)

    # =====================================================
    # BAR CHART WITH COLORED DOT LEGEND + VALUES
    # =====================================================

    def create_bar_card(
        self, row, column, title, subtitle, rows, unit
    ):

        plot_area = self.create_chart_card(
            row, column, title, subtitle
        )

        valid_rows = [
            item for item in rows
            if float(item["amount"] or 0) >= 0
        ]

        valid_rows = valid_rows[:8]

        fig = Figure(
            figsize=(6.2, 2.65),
            dpi=95,
            facecolor=WHITE
        )

        grid = fig.add_gridspec(
            1, 2,
            width_ratios=[1.15, 1],
            wspace=0.05
        )

        ax = fig.add_subplot(grid[0, 0])
        legend_ax = fig.add_subplot(grid[0, 1])

        if not valid_rows:
            ax.text(
                0.5, 0.5,
                "No data available",
                ha="center", va="center",
                color=MUTED,
                transform=ax.transAxes
            )
            ax.axis("off")
            legend_ax.axis("off")

            self.embed_figure(fig, plot_area)
            return

        labels = [str(item["label"]) for item in valid_rows]
        values = [
            float(item["amount"] or 0)
            for item in valid_rows
        ]

        colors = [
            PALETTE[i % len(PALETTE)]
            for i in range(len(values))
        ]

        positions = list(range(len(values)))

        ax.barh(
            positions,
            values,
            color=colors,
            height=0.58
        )

        ax.set_yticks(positions)
        ax.set_yticklabels(
            [self.shorten(label, 13) for label in labels],
            fontsize=8,
            color=TEXT
        )
        ax.invert_yaxis()
        ax.set_xlabel(unit, fontsize=8, color=MUTED)
        ax.tick_params(axis="x", labelsize=8, colors=MUTED)
        ax.tick_params(axis="y", length=0)
        ax.grid(axis="x", alpha=0.16)
        ax.set_axisbelow(True)

        for spine in ax.spines.values():
            spine.set_visible(False)

        max_value = max(values) if values else 0
        ax.set_xlim(0, max_value * 1.25 if max_value else 1)

        for index, value in enumerate(values):
            ax.text(
                value + (max_value * 0.025 if max_value else 0.02),
                index,
                f"{value:,.0f}",
                va="center",
                fontsize=8,
                color=TEXT
            )

        legend_ax.axis("off")
        legend_ax.set_xlim(0, 1)
        legend_ax.set_ylim(0, len(labels) + 0.6)

        for i, label in enumerate(labels):

            y = len(labels) - i - 0.15

            legend_ax.scatter(
                0.04, y,
                s=43,
                color=colors[i],
                marker="o"
            )

            legend_ax.text(
                0.13, y,
                self.shorten(label, 17),
                va="center",
                fontsize=8.5,
                color=TEXT
            )

            legend_ax.text(
                0.98, y,
                f"{values[i]:,.0f}",
                va="center",
                ha="right",
                fontsize=8.5,
                fontweight="bold",
                color=MUTED
            )

        fig.subplots_adjust(
            left=0.18,
            right=0.98,
            top=0.96,
            bottom=0.14
        )

        self.embed_figure(fig, plot_area)

    # =====================================================
    # MONTHLY LINE CHART + SIDE VALUES
    # =====================================================

    def create_line_card(
        self, row, column, title, subtitle, rows
    ):

        plot_area = self.create_chart_card(
            row, column, title, subtitle
        )

        fig = Figure(
            figsize=(6.2, 2.65),
            dpi=95,
            facecolor=WHITE
        )

        grid = fig.add_gridspec(
            1, 2,
            width_ratios=[1.15, 1],
            wspace=0.06
        )

        ax = fig.add_subplot(grid[0, 0])
        legend_ax = fig.add_subplot(grid[0, 1])

        if not rows:
            ax.text(
                0.5, 0.5,
                "No transaction data",
                ha="center", va="center",
                color=MUTED,
                transform=ax.transAxes
            )
            ax.axis("off")
            legend_ax.axis("off")

            self.embed_figure(fig, plot_area)
            return

        months = [str(item["month"]) for item in rows]
        counts = [
            int(item["amount"] or 0)
            for item in rows
        ]

        ax.plot(
            range(len(months)),
            counts,
            color=BLUE,
            marker="o",
            markersize=5,
            linewidth=2
        )

        ax.fill_between(
            range(len(months)),
            counts,
            color=BLUE,
            alpha=0.10
        )

        ax.set_xticks(range(len(months)))
        ax.set_xticklabels(
            months,
            rotation=35,
            ha="right",
            fontsize=7
        )
        ax.tick_params(axis="y", labelsize=8, colors=MUTED)
        ax.grid(axis="y", alpha=0.18)

        for spine in ax.spines.values():
            spine.set_visible(False)

        legend_ax.axis("off")
        legend_ax.set_xlim(0, 1)
        legend_ax.set_ylim(0, len(months) + 0.6)

        for i, (month, count) in enumerate(zip(months, counts)):

            y = len(months) - i - 0.15

            legend_ax.scatter(
                0.04, y,
                s=43,
                color=BLUE,
                marker="o"
            )

            legend_ax.text(
                0.14, y,
                month,
                va="center",
                fontsize=8.5,
                color=TEXT
            )

            legend_ax.text(
                0.98, y,
                f"{count:,} issues",
                va="center",
                ha="right",
                fontsize=8.5,
                fontweight="bold",
                color=MUTED
            )

        fig.subplots_adjust(
            left=0.13,
            right=0.98,
            top=0.96,
            bottom=0.20
        )

        self.embed_figure(fig, plot_area)

    # =====================================================
    # FINES AND OVERDUE CARD
    # =====================================================

    def create_fine_card(
        self, row, column, title, fine_stats
    ):

        card = self.create_chart_card(
            row, column,
            title,
            "Current recorded fine amount and overdue issues"
        )

        fine = float(fine_stats["total_fines"] or 0)
        overdue = int(fine_stats["overdue"] or 0)

        cards = ctk.CTkFrame(
            card,
            fg_color="transparent"
        )
        cards.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=(12, 18)
        )

        cards.grid_columnconfigure(
            0, weight=1, uniform="fine"
        )
        cards.grid_columnconfigure(
            1, weight=1, uniform="fine"
        )

        items = [
            (
                "TOTAL RECORDED FINES",
                f"Rs. {fine:,.2f}",
                "#7C3AED",
                "#F3EFFF"
            ),
            (
                "CURRENTLY OVERDUE",
                f"{overdue:,}",
                "#DC2626",
                "#FEF2F2"
            )
        ]

        for i, (label, value, accent, tint) in enumerate(items):

            panel = ctk.CTkFrame(
                cards,
                fg_color=tint,
                corner_radius=12
            )
            panel.grid(
                row=0, column=i,
                sticky="nsew",
                padx=5, pady=8
            )

            ctk.CTkLabel(
                panel,
                text="●",
                text_color=accent,
                font=("Segoe UI", 20, "bold")
            ).pack(anchor="w", padx=13, pady=(12, 0))

            ctk.CTkLabel(
                panel,
                text=label,
                text_color=MUTED,
                font=("Segoe UI", 9, "bold")
            ).pack(anchor="w", padx=13, pady=(4, 0))

            ctk.CTkLabel(
                panel,
                text=value,
                text_color=accent,
                font=("Segoe UI", 20, "bold")
            ).pack(anchor="w", padx=13, pady=(5, 13))

    # =====================================================
    # MATPLOTLIB EMBEDDING
    # =====================================================

    def embed_figure(self, fig, parent):

        canvas = FigureCanvasTkAgg(
            fig,
            master=parent
        )

        canvas.draw()

        widget = canvas.get_tk_widget()
        widget.configure(
            highlightthickness=0,
            borderwidth=0,
            background=WHITE
        )

        widget.pack(
            fill="both",
            expand=True,
            padx=3,
            pady=3
        )

        self.canvases.append(canvas)

    # =====================================================
    # HELPER
    # =====================================================

    @staticmethod
    def shorten(text, limit=18):

        text = str(text)

        if len(text) > limit:
            return text[:limit - 1] + "…"

        return text
