
import tkinter as tk
from tkinter import ttk, messagebox

from config import (
    BG_COLOR,
    SIDEBAR_COLOR,
    MUTED_COLOR,
    FONT
)


class RoomRegistration:

    # -------------------- ROOM SETTINGS --------------------

    ROOM_RATES = {
        "Single": 120,
        "Double": 180,
        "Deluxe": 250,
        "Suite": 350
    }

    # -------------------- INITIALIZE --------------------

    def __init__(self, parent, app):

        self.parent = parent
        self.app = app

        self.selected_rooms = set()

        self.build_rooms_tab()

    # -------------------- ROOM REGISTRATION --------------------

    def build_rooms_tab(self):

        ttk.Label(
            self.parent,
            text="Room Registration",
            style="PageTitle.TLabel"
        ).pack(anchor="w", pady=(0, 5))

        ttk.Label(
            self.parent,
            text="Register and manage hotel rooms.",
            style="Subtitle.TLabel"
        ).pack(anchor="w", pady=(0, 18))

        # -------------------- ROOM FORM --------------------

        form = ttk.LabelFrame(
            self.parent,
            text="Room Information",
            padding=15
        )

        form.pack(fill="x", pady=(0, 15))

        self.room_number_var = tk.StringVar()
        self.room_type_var = tk.StringVar(value="Single")
        self.rate_var = tk.StringVar(value="120.00")

        # Room ID

        ttk.Label(
            form,
            text="Room ID"
        ).grid(
            row=0, column=0,
            sticky="w", padx=5, pady=5
        )

        self.room_number_entry = ttk.Entry(
            form,
            textvariable=self.room_number_var,
            width=20
        )

        self.room_number_entry.grid(
            row=1, column=0,
            sticky="w", padx=5, pady=5
        )

        # Room Type

        ttk.Label(
            form,
            text="Room Type"
        ).grid(
            row=0, column=1,
            sticky="w", padx=5, pady=5
        )

        self.room_type_box = ttk.Combobox(
            form,
            textvariable=self.room_type_var,
            values=list(self.ROOM_RATES.keys()),
            state="readonly",
            width=18
        )

        self.room_type_box.grid(
            row=1, column=1,
            sticky="w", padx=5, pady=5
        )

        self.room_type_box.bind(
            "<<ComboboxSelected>>",
            self.update_rate
        )

        # Nightly Rate

        ttk.Label(
            form,
            text="Nightly Rate (RM)"
        ).grid(
            row=0, column=2,
            sticky="w", padx=5, pady=5
        )

        self.rate_entry = ttk.Entry(
            form,
            textvariable=self.rate_var,
            width=20,
            state="readonly"
        )

        self.rate_entry.grid(
            row=1, column=2,
            sticky="w", padx=5, pady=5
        )

        # -------------------- FORM BUTTONS --------------------

        button_frame = ttk.Frame(form)

        button_frame.grid(
            row=2,
            column=0,
            columnspan=3,
            sticky="w",
            padx=5,
            pady=(12, 0)
        )

        ttk.Button(
            button_frame,
            text="Add Room",
            style="Accent.TButton",
            command=self.add_room
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            button_frame,
            text="Update Room",
            command=self.update_room
        ).pack(side="left", padx=5)

        ttk.Button(
            button_frame,
            text="Delete Selected",
            command=self.delete_selected_rooms
        ).pack(side="left", padx=5)

        ttk.Button(
            button_frame,
            text="Clear",
            command=self.clear_room_form
        ).pack(side="left", padx=5)

        # -------------------- ROOM LIST --------------------

        list_frame = ttk.LabelFrame(
            self.parent,
            text="Registered Rooms",
            padding=12
        )

        list_frame.pack(fill="both", expand=True)

        selection_frame = ttk.Frame(list_frame)

        selection_frame.pack(
            fill="x",
            pady=(0, 10)
        )

        ttk.Button(
            selection_frame,
            text="Select All",
            command=self.select_all_rooms
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            selection_frame,
            text="Clear Selection",
            command=self.clear_selection
        ).pack(side="left")

        self.selection_label = ttk.Label(
            selection_frame,
            text="0 rooms selected"
        )

        self.selection_label.pack(side="right")

        # -------------------- TREEVIEW --------------------

        columns = (
            "select",
            "room",
            "type",
            "rate",
            "status"
        )

        self.room_tree = ttk.Treeview(
            list_frame,
            columns=columns,
            show="headings",
            height=12,
            selectmode="browse"
        )

        self.room_tree.heading("select", text="Select")
        self.room_tree.heading("room", text="Room ID")
        self.room_tree.heading("type", text="Room Type")
        self.room_tree.heading("rate", text="Nightly Rate")
        self.room_tree.heading("status", text="Status")

        self.room_tree.column(
            "select", width=70, anchor="center"
        )

        self.room_tree.column(
            "room", width=130, anchor="center"
        )

        self.room_tree.column(
            "type", width=150, anchor="center"
        )

        self.room_tree.column(
            "rate", width=130, anchor="center"
        )

        self.room_tree.column(
            "status", width=130, anchor="center"
        )

        self.room_tree.pack(
            fill="both",
            expand=True
        )

        self.room_tree.bind(
            "<<TreeviewSelect>>",
            self.on_room_select
        )

        self.room_tree.bind(
            "<ButtonRelease-1>",
            self.toggle_room_selection
        )

        self.refresh_room_tree()

    # -------------------- UPDATE NIGHTLY RATE --------------------

    def update_rate(self, event=None):

        room_type = self.room_type_var.get()

        rate = self.ROOM_RATES.get(room_type, 0)

        self.rate_var.set(f"{rate:.2f}")

    # -------------------- ADD ROOM --------------------

    def add_room(self):

        room = self.room_number_var.get().strip()

        if len(room) != 3 or not room.isdigit():

            messagebox.showwarning(
                "Invalid Room ID",
                "Room ID must contain exactly 3 digits."
            )
            return

        room_type = self.room_type_var.get()

        if room_type not in self.ROOM_RATES:

            messagebox.showwarning(
                "Missing Information",
                "Please select a room type."
            )
            return

        if self.app.find_room(room):

            messagebox.showerror(
                "Duplicate Room",
                "This Room ID already exists."
            )
            return

        rate = self.ROOM_RATES[room_type]

        new_room = {
            "room_number": room,
            "room_type": room_type,
            "nightly_rate": rate,
            "status": "Available"
        }

        self.app.conn.data["rooms"].append(new_room)

        self.app.conn.commit()

        self.clear_room_form()
        self.refresh_room_tree()
        self.app.refresh_all()

        messagebox.showinfo(
            "Success",
            f"Room {room} added successfully."
        )

    # -------------------- UPDATE ROOM --------------------

    def update_room(self):

        # Get selected room from table

        selected = self.room_tree.selection()

        if selected:

            values = self.room_tree.item(
                selected[0],
                "values"
            )

            room_number = str(values[1])

        else:

            room_number = self.room_number_var.get().strip()

        if not room_number:

            messagebox.showwarning(
                "No Room Selected",
                "Please select a room from the Registered Rooms table."
            )
            return

        room = self.app.find_room(room_number)

        if not room:

            messagebox.showwarning(
                "Room Not Found",
                "The selected room could not be found."
            )
            return

        original_type = room["room_type"]

        # -------------------- POPUP WINDOW --------------------

        update_window = tk.Toplevel(self.parent)

        update_window.title("Update Room")
        update_window.geometry("450x370")
        update_window.resizable(False, False)

        update_window.transient(self.parent)
        update_window.grab_set()

        # -------------------- TITLE --------------------

        ttk.Label(
            update_window,
            text="Update Room Information",
            style="PageTitle.TLabel"
        ).pack(
            anchor="w",
            padx=25,
            pady=(25, 5)
        )

        ttk.Label(
            update_window,
            text="Modify room type and update the nightly rate.",
            style="Subtitle.TLabel"
        ).pack(
            anchor="w",
            padx=25,
            pady=(0, 20)
        )

        # -------------------- FORM --------------------

        form = ttk.Frame(update_window)

        form.pack(
            fill="x",
            padx=25
        )

        # -------------------- ROOM ID --------------------
        tk.Label(
        form,
        text="Room ID",
        font=("Arial", 10),
        bg=BG_COLOR,
        fg="black"
        ).grid(
        row=0,
        column=0,
        sticky="w",
        pady=10
        )

        tk.Label(
        form,
        text=room_number,
        font=("Arial", 10, "bold"),
        bg="#E8E3DA",
        fg="#252525",
        width=25,
        anchor="w",
        padx=8,
        pady=5,
        relief="solid",
        borderwidth=1
    ).grid(
        row=0,
        column=1,
        padx=10,
        sticky="w"
    )
        
        # -------------------- ROOM TYPE --------------------

        ttk.Label(
            form,
            text="Room Type"
        ).grid(
            row=1,
            column=0,
            sticky="w",
            pady=10
        )

        room_type_var = tk.StringVar(
            value=original_type
        )

        room_type_box = ttk.Combobox(
            form,
            textvariable=room_type_var,
            values=list(self.ROOM_RATES.keys()),
            state="readonly",
            width=22
        )

        room_type_box.grid(
            row=1,
            column=1,
            padx=10,
            sticky="w"
        )

        # -------------------- NIGHTLY RATE --------------------

        ttk.Label(
            form,
            text="Nightly Rate (RM)"
        ).grid(
            row=2,
            column=0,
            sticky="w",
            pady=10
        )

        rate_var = tk.StringVar(
            value=f'{room["nightly_rate"]:.2f}'
        )

        rate_entry = ttk.Entry(
            form,
            textvariable=rate_var,
            state="readonly",
            width=25
        )

        rate_entry.grid(
            row=2,
            column=1,
            padx=10,
            sticky="w"
        )

        # -------------------- AUTOMATIC PRICE UPDATE --------------------

        def update_popup_rate(event=None):

            new_type = room_type_var.get()

            new_rate = self.ROOM_RATES.get(new_type, 0)

            rate_var.set(f"{new_rate:.2f}")

        room_type_box.bind(
            "<<ComboboxSelected>>",
            update_popup_rate
        )

        # -------------------- SAVE CHANGES --------------------

        def save_changes():

            new_type = room_type_var.get()

            if new_type == original_type:

                messagebox.showwarning(
                    "No Changes",
                    f"Room {room_number} is already {original_type}.\n"
                    "Please select a different room type.",
                    parent=update_window
                )
                return

            if new_type not in self.ROOM_RATES:

                messagebox.showwarning(
                    "Invalid Room Type",
                    "Please select a valid room type.",
                    parent=update_window
                )
                return

            new_rate = self.ROOM_RATES[new_type]

            # Update Room Information

            room["room_type"] = new_type
            room["nightly_rate"] = new_rate

            # Save Changes

            self.app.conn.commit()

            # Refresh Room List

            self.refresh_room_tree()
            self.app.refresh_all()

            update_window.destroy()

            messagebox.showinfo(
                "Success",
                f"Room {room_number} updated successfully."
            )

        # -------------------- BUTTONS --------------------

        button_frame = ttk.Frame(update_window)

        button_frame.pack(
            fill="x",
            padx=25,
            pady=25
        )

        ttk.Button(
            button_frame,
            text="Save Changes",
            style="Accent.TButton",
            command=save_changes
        ).pack(
            side="left",
            padx=(0, 10)
        )

        ttk.Button(
            button_frame,
            text="Cancel",
            command=update_window.destroy
        ).pack(
            side="left"
        )

    # -------------------- SELECT ROOM --------------------

    def on_room_select(self, event=None):

        selected = self.room_tree.selection()

        if not selected:
            return

        values = self.room_tree.item(
            selected[0],
            "values"
        )

        if not values:
            return

        self.room_number_var.set(values[1])
        self.room_type_var.set(values[2])

        self.update_rate()

    # -------------------- SELECT ALL --------------------

    def select_all_rooms(self):

        self.selected_rooms = {
            str(room["room_number"])
            for room in self.app.conn.data["rooms"]
        }

        self.refresh_room_tree()

    # -------------------- CLEAR SELECTION --------------------

    def clear_selection(self):

        self.selected_rooms.clear()

        self.refresh_room_tree()

    # -------------------- TOGGLE ROOM SELECTION --------------------

    def toggle_room_selection(self, event):

        row = self.room_tree.identify_row(event.y)

        column = self.room_tree.identify_column(event.x)

        if not row or column != "#1":
            return

        values = self.room_tree.item(
            row,
            "values"
        )

        room_number = str(values[1])

        if room_number in self.selected_rooms:

            self.selected_rooms.remove(room_number)

        else:

            self.selected_rooms.add(room_number)

        self.refresh_room_tree()

    # -------------------- DELETE SELECTED ROOMS --------------------

    def delete_selected_rooms(self):

        if not self.selected_rooms:

            messagebox.showwarning(
                "No Selection",
                "Please select at least one room."
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Delete {len(self.selected_rooms)} selected room(s)?"
        )

        if not confirm:
            return

        active_statuses = [
            "Reserved",
            "Checked In",
            "Checked-in"
        ]

        rooms = self.app.conn.data["rooms"]
        bookings = self.app.conn.data["bookings"]

        protected_rooms = []

        for room_number in self.selected_rooms:

            has_active_booking = any(
                str(booking["room_number"]) == room_number
                and booking["status"] in active_statuses
                for booking in bookings
            )

            if has_active_booking:

                protected_rooms.append(room_number)

        if protected_rooms:

            messagebox.showwarning(
                "Cannot Delete",
                "These rooms have active bookings and cannot be deleted:\n"
                + ", ".join(protected_rooms)
            )

        deleted_rooms = [
            room for room in rooms
            if str(room["room_number"]) in self.selected_rooms
            and str(room["room_number"]) not in protected_rooms
        ]

        deleted_numbers = {
            str(room["room_number"])
            for room in deleted_rooms
        }

        self.app.conn.data["rooms"] = [
            room for room in rooms
            if str(room["room_number"]) not in deleted_numbers
        ]

        self.selected_rooms.clear()

        self.app.conn.commit()

        self.refresh_room_tree()
        self.app.refresh_all()

        if deleted_numbers:

            messagebox.showinfo(
                "Success",
                f"{len(deleted_numbers)} room(s) deleted successfully."
            )

    # -------------------- CLEAR FORM --------------------

    def clear_room_form(self):

        self.room_number_var.set("")
        self.room_type_var.set("Single")

        self.update_rate()

        for item in self.room_tree.selection():

            self.room_tree.selection_remove(item)

    # -------------------- REFRESH ROOM LIST --------------------

    def refresh_room_tree(self):

        for item in self.room_tree.get_children():

            self.room_tree.delete(item)

        rooms = self.app.conn.data["rooms"]

        rooms = sorted(
            rooms,
            key=lambda room: str(room["room_number"])
        )

        for room in rooms:

            room_number = str(room["room_number"])

            checkbox = (
                "☑" if room_number in self.selected_rooms else "☐"
            )

            self.room_tree.insert(
                "",
                "end",
                values=(
                    checkbox,
                    room_number,
                    room["room_type"],
                    f"RM {float(room['nightly_rate']):.2f}",
                    room["status"]
                )
            )

        self.selection_label.config(
            text=f"{len(self.selected_rooms)} rooms selected"
        )
