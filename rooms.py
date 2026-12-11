
import customtkinter as ctk
import sqlite3
from tkinter import ttk, messagebox


class RoomsPage(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent, fg_color="#F4F6FA")

        self.pack(fill="both", expand=True)

        self.create_interface()
        self.load_rooms()

    def create_interface(self):

        ctk.CTkLabel(
            self,
            text="Room Management",
            font=("Arial", 28, "bold"),
            text_color="#172554"
        ).pack(anchor="w", pady=15)

        form = ctk.CTkFrame(self, fg_color="white")
        form.pack(fill="x", pady=10)

        self.room_number = ctk.CTkEntry(
            form, placeholder_text="Room Number", width=180
        )
        self.room_number.grid(row=0, column=0, padx=10, pady=15)

        self.room_type = ctk.CTkOptionMenu(
            form,
            values=["Single", "Double", "Deluxe", "Suite"],
            width=180
        )
        self.room_type.grid(row=0, column=1, padx=10, pady=15)

        self.price = ctk.CTkEntry(
            form, placeholder_text="Price per night", width=180
        )
        self.price.grid(row=0, column=2, padx=10, pady=15)

        self.status = ctk.CTkOptionMenu(
            form,
            values=["Available", "Booked", "Maintenance"],
            width=180
        )
        self.status.grid(row=0, column=3, padx=10, pady=15)

        buttons = ctk.CTkFrame(self, fg_color="transparent")
        buttons.pack(fill="x", pady=10)

        ctk.CTkButton(
            buttons, text="Add Room",
            command=self.add_room
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            buttons, text="Update Room",
            fg_color="#D97706",
            hover_color="#B45309",
            command=self.update_room
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            buttons, text="Delete Room",
            fg_color="#DC2626",
            hover_color="#B91C1C",
            command=self.delete_room
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            buttons, text="Clear",
            fg_color="#64748B",
            command=self.clear_fields
        ).pack(side="left", padx=5)

        table_frame = ctk.CTkFrame(self, fg_color="white")
        table_frame.pack(fill="both", expand=True, pady=10)

        columns = (
            "ID", "Room Number", "Room Type",
            "Price", "Status"
        )

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=15
        )

        for col in columns:
            self.table.heading(col, text=col)
            self.table.column(col, width=140, anchor="center")

        self.table.pack(
            fill="both", expand=True, padx=10, pady=10
        )

        self.table.bind(
            "<<TreeviewSelect>>", self.select_room
        )

    def connect_db(self):
        return sqlite3.connect("hotel.db")

    def load_rooms(self):

        for item in self.table.get_children():
            self.table.delete(item)

        conn = self.connect_db()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, room_number, room_type, price, status
            FROM rooms ORDER BY id DESC
        """)

        for room in cursor.fetchall():
            self.table.insert("", "end", values=room)

        conn.close()

    def add_room(self):

        number = self.room_number.get().strip()
        room_type = self.room_type.get()
        price = self.price.get().strip()
        status = self.status.get()

        if not number or not price:
            messagebox.showwarning(
                "Warning", "Fill all required fields!"
            )
            return

        try:
            price = float(price)
            if price <= 0:
                raise ValueError

            conn = self.connect_db()
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO rooms
                (room_number, room_type, price, status)
                VALUES (?, ?, ?, ?)
            """, (number, room_type, price, status))

            conn.commit()
            conn.close()

            self.load_rooms()
            self.clear_fields()

            messagebox.showinfo(
                "Success", "Room added successfully!"
            )

        except ValueError:
            messagebox.showerror(
                "Error", "Enter a valid positive price!"
            )

        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Error", "This room number already exists!"
            )

    def select_room(self, event):

        selected = self.table.selection()

        if not selected:
            return

        values = self.table.item(selected[0], "values")

        self.selected_id = values[0]

        self.room_number.delete(0, "end")
        self.room_number.insert(0, values[1])

        self.room_type.set(values[2])

        self.price.delete(0, "end")
        self.price.insert(0, values[3])

        self.status.set(values[4])

    def update_room(self):

        if not hasattr(self, "selected_id"):
            messagebox.showwarning(
                "Warning", "Select a room first!"
            )
            return

        number = self.room_number.get().strip()
        price = self.price.get().strip()

        if not number or not price:
            messagebox.showwarning(
                "Warning", "Fill all required fields!"
            )
            return

        try:
            price = float(price)
            if price <= 0:
                raise ValueError

            conn = self.connect_db()
            cursor = conn.cursor()

            cursor.execute("""
                UPDATE rooms
                SET room_number=?, room_type=?, price=?, status=?
                WHERE id=?
            """, (
                number,
                self.room_type.get(),
                price,
                self.status.get(),
                self.selected_id
            ))

            conn.commit()
            conn.close()

            self.load_rooms()
            self.clear_fields()

            messagebox.showinfo(
                "Success", "Room updated successfully!"
            )

        except ValueError:
            messagebox.showerror(
                "Error", "Enter a valid positive price!"
            )

        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Error", "This room number already exists!"
            )

    def delete_room(self):

        if not hasattr(self, "selected_id"):
            messagebox.showwarning(
                "Warning", "Select a room first!"
            )
            return

        confirm = messagebox.askyesno(
            "Confirm", "Are you sure you want to delete this room?"
        )

        if confirm:
            conn = self.connect_db()
            cursor = conn.cursor()

            cursor.execute(
                "DELETE FROM rooms WHERE id=?",
                (self.selected_id,)
            )

            conn.commit()
            conn.close()

            self.load_rooms()
            self.clear_fields()

            messagebox.showinfo(
                "Success", "Room deleted successfully!"
            )

    def clear_fields(self):

        self.room_number.delete(0, "end")
        self.price.delete(0, "end")

        self.room_type.set("Single")
        self.status.set("Available")

        if hasattr(self, "selected_id"):
            del self.selected_id

        self.table.selection_remove(
            self.table.selection()
        )
