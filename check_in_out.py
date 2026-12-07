import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from config import FONT


DATE_FORMAT = "%d/%m/%Y"
TIME_FORMAT = "%H:%M"


# -------------------- HELPERS --------------------

def format_booking_id(booking_id):
    """Fixed booking ID format, e.g. 12 -> BK-0012."""
    return f"BK-{int(booking_id):04d}"


def parse_booking_id(text):
    """Turn 'BK-0012' (or a plain number) back into 12."""
    return int(str(text).upper().replace("BK-", ""))


def format_stamp(date_text, time_text):
    """Combine a saved date and time into one display string."""
    if not date_text:
        return "-"

    if time_text:
        return f"{date_text} {time_text}"

    return date_text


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

        # Current Date & Time

        self.now_var = tk.StringVar()

        ttk.Label(
            self.parent,
            textvariable=self.now_var,
            font=(FONT, 10, "bold")
        ).pack(anchor="w", pady=(0, 12))

        self.update_clock()

        # Booking Table

        ttk.Label(
            self.parent,
            text="Booking Records",
            style="PageTitle.TLabel"
        ).pack(anchor="w", pady=(0, 10))

        # Search

        search_frame = ttk.Frame(self.parent)

        search_frame.pack(
            fill="x",
            pady=(0, 8)
        )

        ttk.Label(
            search_frame,
            text="Search:",
            font=(FONT, 10)
        ).pack(side="left", padx=(0, 8))

        self.search_var = tk.StringVar()

        ttk.Entry(
            search_frame,
            textvariable=self.search_var,
            width=32
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            search_frame,
            text="Clear",
            command=lambda: self.search_var.set("")
        ).pack(side="left")

        ttk.Label(
            search_frame,
            text="(booking ID, guest, room or status)",
            font=(FONT, 9)
        ).pack(side="left", padx=10)

        self.check_tree = self.app.create_tree(
            self.parent,
            (
                "id",
                "guest",
                "room",
                "guests",
                "nights",
                "checkin",
                "checkout",
                "cost",
                "status"
            ),
            (
                "Booking ID",
                "Guest Name",
                "Room",
                "Guests",
                "Nights",
                "Check-in",
                "Check-out",
                "Total Cost (RM)",
                "Status"
            ),
            (80, 130, 55, 55, 55, 130, 130, 105, 95)
        )

        # Shorter table so the fields and buttons below stay on screen

        self.check_tree.configure(height=7)

        # Search updates the table as the user types

        self.search_var.trace_add(
            "write",
            lambda *args: self.refresh_check_tree()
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
            padding=(14, 6),
            command=self.check_in
        ).pack(side="left", padx=(0, 10), ipady=4)

        ttk.Button(
            button_frame,
            text="Check-out",
            style="Accent.TButton",
            padding=(14, 6),
            command=self.check_out
        ).pack(side="left", padx=(0, 10), ipady=4)

        ttk.Button(
            button_frame,
            text="Cancel Reservation",
            command=self.cancel_reservation
        ).pack(side="left")

    # -------------------- CLOCK --------------------

    def update_clock(self):

        try:
            self.now_var.set(
                datetime.now().strftime(
                    "Today's Date: %d/%m/%Y    Time: %H:%M:%S"
                )
            )

            self.parent.after(1000, self.update_clock)

        except tk.TclError:
            pass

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

        booking_id = parse_booking_id(values[0])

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

        stamp = datetime.now()

        date_text = stamp.strftime(DATE_FORMAT)
        time_text = stamp.strftime(TIME_FORMAT)

        booking["status"] = "Checked In"
        booking["check_in_date"] = date_text
        booking["check_in_time"] = time_text

        room["status"] = "Occupied"

        self.app.conn.commit()

        messagebox.showinfo(
            "Check-in Successful",
            f'{booking["guest_name"]} has checked in successfully.\n'
            f"Check-in: {date_text} {time_text}"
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

        stamp = datetime.now()

        date_text = stamp.strftime(DATE_FORMAT)
        time_text = stamp.strftime(TIME_FORMAT)

        booking["status"] = "Completed"
        booking["check_out_date"] = date_text
        booking["check_out_time"] = time_text

        room["status"] = "Available"

        self.app.conn.commit()

        messagebox.showinfo(
            "Check-out Successful",
            f'{booking["guest_name"]} has checked out successfully.\n'
            f"Check-out: {date_text} {time_text}"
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

        keyword = self.search_var.get().strip().lower()

        bookings = sorted(
            self.app.conn.data["bookings"],
            key=lambda booking: booking["booking_id"],
            reverse=True
        )

        for booking in bookings:

            booking_id = format_booking_id(booking["booking_id"])

            if keyword:

                searchable = " ".join([
                    booking_id,
                    str(booking["guest_name"]),
                    str(booking["room_number"]),
                    str(booking["status"])
                ]).lower()

                if keyword not in searchable:
                    continue

            self.check_tree.insert(
                "",
                "end",
                values=(
                    booking_id,
                    booking["guest_name"],
                    booking["room_number"],
                    booking.get("guests", "-"),
                    booking["nights"],
                    format_stamp(
                        booking.get("check_in_date"),
                        booking.get("check_in_time")
                    ),
                    format_stamp(
                        booking.get("check_out_date"),
                        booking.get("check_out_time")
                    ),
                    f'{booking["total_cost"]:.2f}',
                    booking["status"]
                )
            )