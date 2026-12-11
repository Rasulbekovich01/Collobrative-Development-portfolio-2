
import customtkinter as ctk
import sqlite3
from tkinter import ttk, messagebox


class CheckInPage(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent, fg_color="#F4F6FA")
        self.pack(fill="both", expand=True)

        self.create_interface()
        self.load_bookings()

    def connect_db(self):
        return sqlite3.connect("hotel.db")

    def create_interface(self):

        ctk.CTkLabel(
            self,
            text="Check-in / Check-out",
            font=("Arial", 28, "bold"),
            text_color="#172554"
        ).pack(anchor="w", pady=15)

        ctk.CTkLabel(
            self,
            text="Manage guest arrivals and departures",
            font=("Arial", 15),
            text_color="#64748B"
        ).pack(anchor="w", pady=5)

        buttons = ctk.CTkFrame(
            self, fg_color="transparent"
        )
        buttons.pack(fill="x", pady=15)

        ctk.CTkButton(
            buttons,
            text="Check-in Guest",
            fg_color="#16A34A",
            hover_color="#15803D",
            command=self.check_in
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            buttons,
            text="Check-out Guest",
            fg_color="#DC2626",
            hover_color="#B91C1C",
            command=self.check_out
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            buttons,
            text="Refresh",
            fg_color="#64748B",
            command=self.load_bookings
        ).pack(side="left", padx=5)

        table_frame = ctk.CTkFrame(
            self, fg_color="white"
        )
        table_frame.pack(fill="both", expand=True, pady=10)

        columns = (
            "ID", "Customer", "Room",
            "Check-in", "Check-out",
            "Total Price", "Status"
        )

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        for col in columns:
            self.table.heading(col, text=col)
            self.table.column(
                col, width=120, anchor="center"
            )

        self.table.pack(
            fill="both", expand=True, padx=10, pady=10
        )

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

    def get_selected_booking(self):

        selected = self.table.selection()

        if not selected:
            messagebox.showwarning(
                "Warning", "Please select a booking!"
            )
            return None

        return self.table.item(
            selected[0], "values"
        )

    def check_in(self):

        booking = self.get_selected_booking()

        if not booking:
            return

        booking_id = booking[0]

        if booking[6] != "Booked":
            messagebox.showwarning(
                "Warning",
                "Only booked reservations can check in!"
            )
            return

        if not messagebox.askyesno(
            "Confirm Check-in",
            f"Check in {booking[1]}?"
        ):
            return

        conn = self.connect_db()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE bookings
            SET status = 'Checked-in'
            WHERE id = ? AND status = 'Booked'
        """, (booking_id,))

        if cursor.rowcount == 1:
            cursor.execute("""
                UPDATE rooms
                SET status = 'Booked'
                WHERE id = (
                    SELECT room_id FROM bookings WHERE id = ?
                )
            """, (booking_id,))

            conn.commit()
            messagebox.showinfo(
                "Success", "Guest checked in successfully!"
            )
        else:
            conn.rollback()
            messagebox.showerror(
                "Error", "Booking status has changed!"
            )

        conn.close()
        self.load_bookings()

    def check_out(self):

        booking = self.get_selected_booking()

        if not booking:
            return

        booking_id = booking[0]

        if booking[6] != "Checked-in":
            messagebox.showwarning(
                "Warning",
                "Only checked-in guests can check out!"
            )
            return

        if not messagebox.askyesno(
            "Confirm Check-out",
            f"Check out {booking[1]}?"
        ):
            return

        conn = self.connect_db()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE bookings
            SET status = 'Checked-out'
            WHERE id = ? AND status = 'Checked-in'
        """, (booking_id,))

        if cursor.rowcount == 1:

            cursor.execute("""
                UPDATE rooms
                SET status = 'Available'
                WHERE id = (
                    SELECT room_id FROM bookings WHERE id = ?
                )
            """, (booking_id,))

            conn.commit()

            messagebox.showinfo(
                "Success", "Guest checked out successfully!"
            )

        else:
            conn.rollback()
            messagebox.showerror(
                "Error", "Booking status has changed!"
            )

        conn.close()
        self.load_bookings()
