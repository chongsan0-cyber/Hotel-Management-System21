
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from tkcalendar import DateEntry

from config import FONT


class GuestBooking:

    def __init__(self, parent, app):

        self.parent = parent
        self.app = app

        self.build_booking_tab()

    # ==================================================
    # BUILD BOOKING PAGE
    # ==================================================

    def build_booking_tab(self):

        ttk.Label(
            self.parent,
            text="Guest Booking",
            style="PageTitle.TLabel"
        ).pack(anchor="w", pady=(0, 5))

        ttk.Label(
            self.parent,
            text="Create and manage guest reservations.",
            style="Subtitle.TLabel"
        ).pack(anchor="w", pady=(0, 18))

        form = ttk.LabelFrame(
            self.parent,
            text="Create Reservation",
            padding=15
        )

        form.pack(fill="x")

        self.guest_name_var = tk.StringVar()
        self.booking_room_var = tk.StringVar()
        self.nights_var = tk.StringVar(value="1")
        self.booking_time_var = tk.StringVar(value="14:00")

        self.booking_cost_var = tk.StringVar(
            value="Estimated Cost: RM 0.00"
        )

        # -------------------- GUEST NAME --------------------

        ttk.Label(
            form,
            text="Guest Name"
        ).grid(
            row=0, column=0,
            sticky="w", padx=5, pady=5
        )

        ttk.Entry(
            form,
            textvariable=self.guest_name_var,
            width=22
        ).grid(
            row=1, column=0,
            sticky="ew", padx=5
        )

        # -------------------- AVAILABLE ROOM --------------------

        ttk.Label(
            form,
            text="Available Room"
        ).grid(
            row=0, column=1,
            sticky="w", padx=5, pady=5
        )

        self.booking_room_box = ttk.Combobox(
            form,
            textvariable=self.booking_room_var,
            state="readonly",
            width=18
        )

        self.booking_room_box.grid(
            row=1, column=1,
            sticky="ew", padx=5
        )

        self.booking_room_box.bind(
            "<<ComboboxSelected>>",
            self.calculate_booking_cost
        )

        # -------------------- NUMBER OF NIGHTS --------------------

        ttk.Label(
            form,
            text="Number of Nights"
        ).grid(
            row=0, column=2,
            sticky="w", padx=5, pady=5
        )

        nights_entry = ttk.Entry(
            form,
            textvariable=self.nights_var,
            width=12
        )

        nights_entry.grid(
            row=1, column=2,
            sticky="ew", padx=5
        )

        nights_entry.bind(
            "<KeyRelease>",
            self.calculate_booking_cost
        )

        # -------------------- CHECK-IN DATE --------------------

        ttk.Label(
            form,
            text="Check-in Date"
        ).grid(
            row=0, column=3,
            sticky="w", padx=5, pady=5
        )

        self.booking_date = DateEntry(
            form,
            width=14,
            date_pattern="yyyy-mm-dd",
            background="#252525",
            foreground="white",
            borderwidth=2
        )

        self.booking_date.grid(
            row=1, column=3,
            sticky="ew", padx=5
        )
# -------------------- CHECK-IN TIME --------------------

        ttk.Label(
        form,
        text="Check-in Time"
        ).grid(
        row=0, column=4,
        sticky="w", padx=5, pady=5
        )

        time_options = [
        f"{hour:02d}:{minute:02d}"
        for hour in range(9, 24)
        for minute in (0, 15, 30, 45)
        ]

        self.booking_time_var = tk.StringVar(value="14:00")

        self.booking_time_box = ttk.Combobox(
        form,
        textvariable=self.booking_time_var,
        values=time_options,
        state="readonly",
        width=12
    )

        self.booking_time_box.grid(
        row=1, column=4,
        sticky="ew", padx=5
        )

        # -------------------- ESTIMATED COST --------------------

        ttk.Label(
            form,
            textvariable=self.booking_cost_var,
            font=(FONT, 11, "bold"),
            foreground="#A18432",
            background="#FFFFFF"
        ).grid(
            row=2,
            column=0,
            columnspan=5,
            sticky="w",
            padx=5,
            pady=12
        )

        for col in range(5):
            form.columnconfigure(col, weight=1)

        # -------------------- CREATE BOOKING BUTTON --------------------

        ttk.Button(
            form,
            text="Create Booking",
            style="Accent.TButton",
            command=self.create_booking
        ).grid(
            row=3,
            column=0,
            sticky="w",
            padx=5,
            pady=5
        )

        # -------------------- BOOKING RECORDS --------------------

        ttk.Label(
            self.parent,
            text="Booking Records",
            style="PageTitle.TLabel"
        ).pack(anchor="w", pady=(20, 10))

        self.booking_tree = self.app.create_tree(
            self.parent,
            (
                "id",
                "guest",
                "room",
                "nights",
                "cost",
                "status"
            ),
            (
                "Booking ID",
                "Guest Name",
                "Room",
                "Nights",
                "Total Cost (RM)",
                "Status"
            ),
            (90, 190, 90, 80, 140, 120)
        )

    # ==================================================
    # CALCULATE BOOKING COST
    # ==================================================

    def calculate_booking_cost(self, _event=None):

        room_number = self.booking_room_var.get()

        try:
            nights = int(self.nights_var.get())

            if nights < 1:
                raise ValueError

        except ValueError:

            self.booking_cost_var.set(
                "Estimated Cost: Please enter valid nights"
            )
            return

        if not room_number:

            self.booking_cost_var.set(
                "Estimated Cost: RM 0.00"
            )
            return

        room = self.app.find_room(room_number)

        if room:

            total = room["nightly_rate"] * nights

            self.booking_cost_var.set(
                f"Estimated Cost: RM {total:.2f}"
            )

    # ==================================================
    # CREATE BOOKING
    # ==================================================

    def create_booking(self):

        guest = self.guest_name_var.get().strip()
        room_number = self.booking_room_var.get()

        if not guest or not room_number:

            messagebox.showwarning(
                "Missing Information",
                "Enter guest name and select a room."
            )
            return

        # Validate number of nights
        try:
            nights = int(self.nights_var.get())

            if nights < 1:
                raise ValueError

        except ValueError:

            messagebox.showerror(
                "Invalid Nights",
                "Number of nights must be a whole number above 0."
            )
            return

        # Get selected check-in date
        check_in_date = self.booking_date.get_date().strftime(
            "%Y-%m-%d"
        )

        # Validate check-in time
        check_in_time = self.booking_time_var.get().strip()

        try:

            check_in_time = datetime.strptime(
                check_in_time,
                "%H:%M"
            ).strftime("%H:%M")

        except ValueError:

            messagebox.showerror(
                "Invalid Time",
                "Please enter time in HH:MM format.\nExample: 14:30"
            )
            return

        # Check room availability
        room = self.app.find_room(room_number)

        if not room or room["status"] != "Available":

            messagebox.showerror(
                "Room Unavailable",
                "Please select another available room."
            )

            self.app.refresh_all()
            return

        # Calculate total cost
        total = room["nightly_rate"] * nights

        # Generate Booking ID
        booking_id = self.app.conn.data["next_booking_id"]

        new_booking = {
            "booking_id": booking_id,
            "guest_name": guest,
            "room_number": room_number,
            "nights": nights,
            "total_cost": total,
            "status": "Reserved",

            # Planned check-in schedule
            "scheduled_check_in_date": check_in_date,
            "scheduled_check_in_time": check_in_time
        }

        self.app.conn.data["bookings"].append(new_booking)

        self.app.conn.data["next_booking_id"] += 1

        room["status"] = "Reserved"

        self.app.conn.commit()

        messagebox.showinfo(
            "Booking Successful",
            f"Booking created successfully!\n"
            f"Booking ID: {booking_id}\n"
            f"Check-in Date: {check_in_date}\n"
            f"Check-in Time: {check_in_time}\n"
            f"Estimated Cost: RM {total:.2f}"
        )

        # Clear form
        self.guest_name_var.set("")
        self.nights_var.set("1")
        self.booking_time_var.set("14:00")

        self.app.refresh_all()

    # ==================================================
    # REFRESH BOOKING ROOM OPTIONS
    # ==================================================

    def refresh_booking_room_options(self):

        available_rooms = []

        for room in self.app.conn.data["rooms"]:

            if room["status"] == "Available":

                available_rooms.append(
                    room["room_number"]
                )

        available_rooms.sort()

        self.booking_room_box["values"] = available_rooms

        if self.booking_room_var.get() not in available_rooms:

            self.booking_room_var.set("")

        self.calculate_booking_cost()

    # ==================================================
    # REFRESH BOOKING TABLE
    # ==================================================

    def refresh_booking_tree(self):

        for item in self.booking_tree.get_children():

            self.booking_tree.delete(item)

        bookings = sorted(
            self.app.conn.data["bookings"],
            key=lambda booking: booking["booking_id"],
            reverse=True
        )

        for booking in bookings:

            self.booking_tree.insert(
                "",
                "end",
                values=(
                    booking["booking_id"],
                    booking["guest_name"],
                    booking["room_number"],
                    booking["nights"],
                    f'{float(booking["total_cost"]):.2f}',
                    booking["status"]
                )
            )
