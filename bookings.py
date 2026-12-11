
import customtkinter as ctk
import sqlite3
from tkinter import ttk, messagebox
from datetime import datetime


class BookingsPage(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent, fg_color="#F4F6FA")
        self.pack(fill="both", expand=True)

        self.create_interface()
        self.load_options()
        self.load_bookings()

    def connect_db(self):
        return sqlite3.connect("hotel.db")

    def create_interface(self):

        ctk.CTkLabel(
            self,
            text="Booking Management",
            font=("Arial", 28, "bold"),
            text_color="#172554"
        ).pack(anchor="w", pady=15)

        form = ctk.CTkFrame(self, fg_color="white")
        form.pack(fill="x", pady=10)

        ctk.CTkLabel(
            form, text="Select Customer"
        ).grid(row=0, column=0, padx=10, pady=5)

        ctk.CTkLabel(
            form, text="Select Room"
        ).grid(row=0, column=1, padx=10, pady=5)

        ctk.CTkLabel(
            form, text="Check-in (YYYY-MM-DD)"
        ).grid(row=2, column=0, padx=10, pady=5)

        ctk.CTkLabel(
            form, text="Check-out (YYYY-MM-DD)"
        ).grid(row=2, column=1, padx=10, pady=5)

        self.customer = ctk.CTkOptionMenu(
            form, values=["No customers"], width=220
        )
        self.customer.grid(row=1, column=0, padx=10, pady=10)

        self.room = ctk.CTkOptionMenu(
            form, values=["No rooms"], width=220
        )
        self.room.grid(row=1, column=1, padx=10, pady=10)

        self.check_in = ctk.CTkEntry(
            form, placeholder_text="2026-12-15", width=220
        )
        self.check_in.grid(row=3, column=0, padx=10, pady=10)

        self.check_out = ctk.CTkEntry(
            form, placeholder_text="2026-12-18", width=220
        )
        self.check_out.grid(row=3, column=1, padx=10, pady=10)

        ctk.CTkButton(
            form,
            text="Calculate Price",
            command=self.calculate_price
        ).grid(row=4, column=0, padx=10, pady=10)

        self.price_label = ctk.CTkLabel(
            form,
            text="Total: 0",
            font=("Arial", 18, "bold"),
            text_color="#2563EB"
        )
        self.price_label.grid(row=4, column=1, padx=10, pady=10)

        buttons = ctk.CTkFrame(
            self, fg_color="transparent"
        )
        buttons.pack(fill="x", pady=10)

        ctk.CTkButton(
            buttons,
            text="Create Booking",
            command=self.add_booking
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            buttons,
            text="Refresh",
            fg_color="#64748B",
            command=self.refresh
        ).pack(side="left", padx=5)

        table_frame = ctk.CTkFrame(
            self, fg_color="white"
        )
        table_frame.pack(fill="both", expand=True, pady=10)

        columns = (
            "ID", "Customer", "Room",
            "Check-in", "Check-out", "Total", "Status"
        )

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        for col in columns:
            self.table.heading(col, text=col)
            self.table.column(
                col, width=115, anchor="center"
            )

        self.table.pack(
            fill="both", expand=True, padx=10, pady=10
        )

    def load_options(self):

        conn = self.connect_db()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT id, name FROM customers ORDER BY name"
        )
        customers = cursor.fetchall()

        cursor.execute("""
            SELECT id, room_number
            FROM rooms
            WHERE status = 'Available'
            ORDER BY room_number
        """)
        rooms = cursor.fetchall()

        conn.close()

        self.customer_map = {
            f"{row[0]} - {row[1]}": row[0]
            for row in customers
        }

        self.room_map = {
            f"{row[0]} - Room {row[1]}": row[0]
            for row in rooms
        }

        customer_values = list(self.customer_map) or ["No customers"]
        room_values = list(self.room_map) or ["No rooms"]

        self.customer.configure(values=customer_values)
        self.room.configure(values=room_values)

        self.customer.set(customer_values[0])
        self.room.set(room_values[0])

    def get_booking_data(self):

        customer_key = self.customer.get()
        room_key = self.room.get()

        if customer_key not in self.customer_map:
            raise ValueError("Please add a customer first!")

        if room_key not in self.room_map:
            raise ValueError("Please add an available room first!")

        customer_id = self.customer_map[customer_key]
        room_id = self.room_map[room_key]

        start_text = self.check_in.get().strip()
        end_text = self.check_out.get().strip()

        start = datetime.strptime(
            start_text, "%Y-%m-%d"
        ).date()

        end = datetime.strptime(
            end_text, "%Y-%m-%d"
        ).date()

        if start < datetime.today().date():
            raise ValueError("Check-in cannot be in the past!")

        if end <= start:
            raise ValueError(
                "Check-out must be after check-in!"
            )

        return customer_id, room_id, start, end

    def calculate_price(self):

        try:
            customer_id, room_id, start, end = (
                self.get_booking_data()
            )

            conn = self.connect_db()
            cursor = conn.cursor()

            cursor.execute(
                "SELECT price FROM rooms WHERE id=?",
                (room_id,)
            )

            result = cursor.fetchone()
            conn.close()

            if not result:
                raise ValueError("Room not found!")

            nights = (end - start).days
            total = nights * result[0]

            self.price_label.configure(
                text=f"Total: {total:,.2f}"
            )

        except ValueError as error:
            messagebox.showerror("Error", str(error))

    def add_booking(self):

        try:
            customer_id, room_id, start, end = (
                self.get_booking_data()
            )

            conn = self.connect_db()
            cursor = conn.cursor()

            cursor.execute(
                "SELECT price, status FROM rooms WHERE id=?",
                (room_id,)
            )
            room = cursor.fetchone()

            if not room or room[1] != "Available":
                conn.close()
                raise ValueError("Room is not available!")

            cursor.execute("""
                SELECT id FROM bookings
                WHERE room_id = ?
                AND status != 'Cancelled'
                AND check_in < ?
                AND check_out > ?
            """, (
                room_id,
                end.isoformat(),
                start.isoformat()
            ))

            if cursor.fetchone():
                conn.close()
                raise ValueError(
                    "This room is already booked for these dates!"
                )

            nights = (end - start).days
            total = nights * room[0]

            cursor.execute("""
                INSERT INTO bookings
                (customer_id, room_id, check_in,
                 check_out, total_price, status)
                VALUES (?, ?, ?, ?, ?, 'Booked')
            """, (
                customer_id,
                room_id,
                start.isoformat(),
                end.isoformat(),
                total
            ))

            conn.commit()
            conn.close()

            self.load_bookings()
            self.price_label.configure(text="Total: 0")

            messagebox.showinfo(
                "Success",
                f"Booking created!\nTotal: {total:,.2f}"
            )

        except ValueError as error:
            messagebox.showerror("Booking Error", str(error))

        except sqlite3.Error as error:
            messagebox.showerror("Database Error", str(error))

    def load_bookings(self):

        for item in self.table.get_children():
            self.table.delete(item)

        conn = self.connect_db()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT b.id, c.name, r.room_number,
                   b.check_in, b.check_out,
                   b.total_price, b.status
            FROM bookings b
            LEFT JOIN customers c ON b.customer_id = c.id
            LEFT JOIN rooms r ON b.room_id = r.id
            ORDER BY b.id DESC
        """)

        for booking in cursor.fetchall():
            self.table.insert("", "end", values=booking)

        conn.close()

    def refresh(self):
        self.load_options()
        self.load_bookings()
