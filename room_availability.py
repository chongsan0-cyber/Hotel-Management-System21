
import tkinter as tk
from tkinter import ttk

from config import FONT


class RoomAvailability:

    def __init__(self, parent, app):
        self.parent = parent
        self.app = app

        self.build_availability_tab()

    def build_availability_tab(self):

        # ==============================
        # PAGE TITLE
        # ==============================

        ttk.Label(
            self.parent,
            text="Room Availability",
            style="PageTitle.TLabel"
        ).pack(anchor="w", pady=(0, 5))

        ttk.Label(
            self.parent,
            text="View and filter rooms by their current status and type.",
            style="Subtitle.TLabel"
        ).pack(anchor="w", pady=(0, 18))

        # ==============================
        # SUMMARY CARDS
        # ==============================

        summary_frame = ttk.Frame(self.parent)
        summary_frame.pack(fill="x", pady=(0, 20))

        self.total_var = tk.StringVar(value="0")
        self.available_var = tk.StringVar(value="0")
        self.occupied_var = tk.StringVar(value="0")

        cards = [
            ("TOTAL ROOMS", self.total_var, "#D9B978"),
            ("AVAILABLE ROOMS", self.available_var, "#6EAA7B"),
            ("OCCUPIED ROOMS", self.occupied_var, "#D99B65")
        ]

        for title, variable, color in cards:

            card = tk.Frame(
                summary_frame,
                bg=color,
                padx=18,
                pady=15
            )

            card.pack(
                side="left",
                fill="both",
                expand=True,
                padx=(0, 12)
            )

            tk.Label(
                card,
                text=title,
                font=(FONT, 9, "bold"),
                bg=color,
                fg="#252525"
            ).pack(anchor="w")

            tk.Label(
                card,
                textvariable=variable,
                font=(FONT, 23, "bold"),
                bg=color,
                fg="#252525"
            ).pack(anchor="w", pady=(5, 0))

        # ==============================
        # SEARCH ROOM
        # ==============================

        search_frame = ttk.Frame(self.parent)
        search_frame.pack(fill="x", pady=(0, 12))

        ttk.Label(
            search_frame,
            text="Search Room:"
        ).pack(side="left", padx=(0, 8))

        self.search_var = tk.StringVar()

        search_entry = ttk.Entry(
            search_frame,
            textvariable=self.search_var,
            width=25
        )

        search_entry.pack(side="left", padx=(0, 8))

       

        ttk.Button(
            search_frame,
            text="Search",
            style="Accent.TButton",
            command=self.refresh_availability
        ).pack(side="left")

        ttk.Button(
            search_frame,
            text="Reset",
            command=self.clear_filters
            ).pack(side="left", padx=5)

        # ==============================
        # FILTERS
        # ==============================

        filters = ttk.Frame(self.parent)
        filters.pack(fill="x", pady=(0, 15))

        self.availability_status_var = tk.StringVar(value="All")
        self.availability_type_var = tk.StringVar(value="All")

        ttk.Label(
            filters,
            text="Filter by Status:"
        ).pack(side="left", padx=(0, 5))

        status_box = ttk.Combobox(
            filters,
            textvariable=self.availability_status_var,
            values=[
                "All",
                "Available",
                "Reserved",
                "Occupied",
                "Maintenance"
            ],
            state="readonly",
            width=15
        )

        status_box.pack(side="left", padx=(0, 18))

        ttk.Label(
            filters,
            text="Filter by Room Type:"
        ).pack(side="left", padx=(0, 5))

        type_box = ttk.Combobox(
            filters,
            textvariable=self.availability_type_var,
            values=[
                "All",
                "Single",
                "Double",
                "Deluxe",
                "Suite"
            ],
            state="readonly",
            width=15
        )

        type_box.pack(side="left", padx=(0, 10))

        ttk.Button(
            filters,
            text="Apply Filter",
            style="Accent.TButton",
            command=self.refresh_availability
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            filters,
            text="Clear Filter",
            command=self.clear_filters
        ).pack(side="left")

        # ==============================
        # ROOM TABLE
        # ==============================

        self.availability_tree = self.app.create_tree(
            self.parent,
            ("room", "type", "rate", "status"),
            (
                "Room Number",
                "Room Type",
                "Nightly Rate (RM)",
                "Status"
            ),
            (160, 200, 200, 180)
        )

        # Configure No Results Message
        self.availability_tree.tag_configure(
            "no_result",
            foreground="#C87968",
            font=(FONT, 11, "bold")
        )

        # Load rooms when page opens
        self.refresh_availability()

    # ==============================
    # UPDATE SUMMARY CARDS
    # ==============================

    def update_summary(self):

        rooms = self.app.conn.data["rooms"]

        total = len(rooms)

        available = sum(
            1 for room in rooms
            if room["status"] == "Available"
        )

        occupied = sum(
            1 for room in rooms
            if room["status"] == "Occupied"
        )

        self.total_var.set(str(total))
        self.available_var.set(str(available))
        self.occupied_var.set(str(occupied))

    # ==============================
    # REFRESH AVAILABILITY
    # ==============================

    def refresh_availability(self):

        # Clear existing table
        for item in self.availability_tree.get_children():
            self.availability_tree.delete(item)

        rooms = self.app.conn.data["rooms"]

        selected_status = self.availability_status_var.get()
        selected_type = self.availability_type_var.get()
        search_text = self.search_var.get().strip().lower()

        matched_rooms = []

        for room in rooms:

            # Search by Room Number
            if search_text and search_text not in str(
                room["room_number"]
            ).lower():
                continue

            # Filter by Status
            if (
                selected_status != "All"
                and room["status"] != selected_status
            ):
                continue

            # Filter by Room Type
            if (
                selected_type != "All"
                and room["room_type"] != selected_type
            ):
                continue

            matched_rooms.append(room)

        # Display matching rooms
        for room in matched_rooms:

            self.availability_tree.insert(
                "",
                "end",
                values=(
                    room["room_number"],
                    room["room_type"],
                    f'{room["nightly_rate"]:.2f}',
                    room["status"]
                )
            )

        # Display No Results INSIDE the table
        if not matched_rooms:

            self.availability_tree.insert(
                "",
                "end",
                values=(
                    "No rooms found.",
                    "",
                    "",
                    ""
                ),
                tags=("no_result",)
            )

        # Update Summary Cards
        self.update_summary()

    # ==============================
    # CLEAR FILTERS
    # ==============================

    def clear_filters(self):

        self.search_var.set("")
        self.availability_status_var.set("All")
        self.availability_type_var.set("All")

        self.refresh_availability()
