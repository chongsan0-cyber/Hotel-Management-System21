
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from config import FONT


class CheckInOut:

    def __init__(self, parent, app):
        self.parent = parent
        self.app = app

        self.build_check_in_out_tab()

    # -------------------- BUILD PAGE --------------------

    def build_check_in_out_tab(self):

        ttk.Label(
            self.parent,
            text="Check-in & Check-out",
            style="PageTitle.TLabel"
        ).pack(anchor="w", pady=(0, 5))

        ttk.Label(
            self.parent,
            text="Manage guest arrivals, departures and reservations.",
            style="Subtitle.TLabel"
        ).pack(anchor="w", pady=(0, 18))

        # Current Date

        today = datetime.now().strftime("%d/%m/%Y")

        ttk.Label(
            self.parent,
            text=f"Today's Date: {today}",
            font=(FONT, 10, "bold")
        ).pack(anchor="w", pady=(0, 12))

        # Booking Table

        ttk.Label(
            self.parent,
            text="Booking Records",
            style="PageTitle.TLabel"
        ).pack(anchor="w", pady=(0, 10))

        self.check_tree = self.app.create_tree(
            self.parent,
            ("id", "guest", "room", "nights", "cost", "status"),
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

        # Action Buttons

        button_frame = ttk.Frame(self.parent)

        button_frame.pack(
            fill="x",
            pady=15
        )

        ttk.Button(
            button_frame,
            text="Check-in",
            style="Accent.TButton",
            command=self.check_in
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            button_frame,
            text="Check-out",
            style="Accent.TButton",
            command=self.check_out
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            button_frame,
            text="Cancel Reservation",
            command=self.cancel_reservation
        ).pack(side="left")

        # Date Information

        self.date_var = tk.StringVar(
            value="Select a booking to view its date information."
        )

        ttk.Label(
            self.parent,
            textvariable=self.date_var,
            font=(FONT, 10),
            wraplength=700
        ).pack(anchor="w", pady=10)

    # -------------------- GET SELECTED BOOKING --------------------

    def get_selected_booking(self):

        selected = self.check_tree.selection()

        if not selected:
            messagebox.showwarning(
                "No Selection",
                "Please select a booking record first."
            )
            return None

        values = self.check_tree.item(
            selected[0],
            "values"
        )

        booking_id = int(values[0])

        return self.app.find_booking(booking_id)

    # -------------------- CHECK-IN --------------------

    def check_in(self):

        booking = self.get_selected_booking()

        if not booking:
            return

        if booking["status"] != "Reserved":
            messagebox.showwarning(
                "Invalid Booking",
                "Only reserved bookings can check in."
            )
            return

        room = self.app.find_room(
            booking["room_number"]
        )

        if not room:
            messagebox.showerror(
                "Room Not Found",
                "The room associated with this booking does not exist."
            )
            return

        if room["status"] != "Reserved":
            messagebox.showerror(
                "Room Unavailable",
                "This room is not available for check-in."
            )
            return

        today = datetime.now().strftime("%d/%m/%Y")

        booking["status"] = "Checked In"
        booking["check_in_date"] = today

        room["status"] = "Occupied"

        self.app.conn.commit()

        messagebox.showinfo(
            "Check-in Successful",
            f'{booking["guest_name"]} has checked in successfully.\n'
            f"Check-in Date: {today}"
        )

        self.app.refresh_all()

    # -------------------- CHECK-OUT --------------------

    def check_out(self):

        booking = self.get_selected_booking()

        if not booking:
            return

        if booking["status"] != "Checked In":
            messagebox.showwarning(
                "Invalid Booking",
                "Only checked-in guests can check out."
            )
            return

        room = self.app.find_room(
            booking["room_number"]
        )

        if not room:
            messagebox.showerror(
                "Room Not Found",
                "The room associated with this booking does not exist."
            )
            return

        today = datetime.now().strftime("%d/%m/%Y")

        booking["status"] = "Completed"
        booking["check_out_date"] = today

        room["status"] = "Available"

        self.app.conn.commit()

        messagebox.showinfo(
            "Check-out Successful",
            f'{booking["guest_name"]} has checked out successfully.\n'
            f"Check-out Date: {today}"
        )

        self.app.refresh_all()

    # -------------------- CANCEL RESERVATION --------------------

    def cancel_reservation(self):

        booking = self.get_selected_booking()

        if not booking:
            return

        if booking["status"] != "Reserved":
            messagebox.showwarning(
                "Invalid Action",
                "Only reserved bookings can be cancelled."
            )
            return

        confirm = messagebox.askyesno(
            "Cancel Reservation",
            "Are you sure you want to cancel this reservation?"
        )

        if not confirm:
            return

        room = self.app.find_room(
            booking["room_number"]
        )

        booking["status"] = "Cancelled"

        if room and room["status"] == "Reserved":
            room["status"] = "Available"

        self.app.conn.commit()

        messagebox.showinfo(
            "Reservation Cancelled",
            "The reservation has been cancelled successfully."
        )

        self.app.refresh_all()

    # -------------------- REFRESH TABLE --------------------

    def refresh_check_tree(self):

        for item in self.check_tree.get_children():
            self.check_tree.delete(item)

        bookings = sorted(
            self.app.conn.data["bookings"],
            key=lambda booking: booking["booking_id"],
            reverse=True
        )

        for booking in bookings:

            self.check_tree.insert(
                "",
                "end",
                values=(
                    booking["booking_id"],
                    booking["guest_name"],
                    booking["room_number"],
                    booking["nights"],
                    f'{booking["total_cost"]:.2f}',
                    booking["status"]
                )
            )
