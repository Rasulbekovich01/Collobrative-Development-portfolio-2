
import customtkinter as ctk
import sqlite3
from tkinter import ttk, messagebox
from datetime import date, datetime


class PaymentsPage(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent, fg_color="#F4F6FA")
        self.pack(fill="both", expand=True)

        self.create_interface()
        self.load_bookings()
        self.load_payments()

    def connect_db(self):
        return sqlite3.connect("hotel.db")

    def create_interface(self):

        ctk.CTkLabel(
            self,
            text="Payment Management",
            font=("Arial", 28, "bold"),
            text_color="#172554"
        ).pack(anchor="w", pady=15)

        ctk.CTkLabel(
            self,
            text="Manage guest payments and outstanding balances",
            font=("Arial", 15),
            text_color="#64748B"
        ).pack(anchor="w", pady=5)

        form = ctk.CTkFrame(self, fg_color="white")
        form.pack(fill="x", pady=15, padx=5)

        ctk.CTkLabel(
            form, text="Select Booking",
            font=("Arial", 14, "bold")
        ).grid(row=0, column=0, padx=10, pady=10)

        self.booking_menu = ctk.CTkOptionMenu(
            form,
            values=["No bookings"],
            width=280,
            command=self.update_balance
        )
        self.booking_menu.grid(row=1, column=0, padx=10, pady=5)

        ctk.CTkLabel(
            form, text="Payment Amount",
            font=("Arial", 14, "bold")
        ).grid(row=0, column=1, padx=10, pady=10)

        self.amount_entry = ctk.CTkEntry(
            form,
            placeholder_text="Enter amount",
            width=180
        )
        self.amount_entry.grid(row=1, column=1, padx=10, pady=5)

        ctk.CTkLabel(
            form, text="Payment Method",
            font=("Arial", 14, "bold")
        ).grid(row=0, column=2, padx=10, pady=10)

        self.method_menu = ctk.CTkOptionMenu(
            form,
            values=["Cash", "Card", "Bank Transfer"],
            width=180
        )
        self.method_menu.grid(row=1, column=2, padx=10, pady=5)

        self.balance_label = ctk.CTkLabel(
            form,
            text="Total: 0 | Paid: 0 | Remaining: 0",
            font=("Arial", 14, "bold"),
            text_color="#2563EB"
        )
        self.balance_label.grid(
            row=2, column=0, columnspan=3, pady=15
        )

        ctk.CTkButton(
            form,
            text="Add Payment",
            fg_color="#16A34A",
            hover_color="#15803D",
            command=self.add_payment
        ).grid(row=3, column=0, pady=15, padx=10)

        ctk.CTkButton(
            form,
            text="Refresh",
            fg_color="#64748B",
            command=self.refresh
        ).grid(row=3, column=1, pady=15, padx=10)

        ctk.CTkLabel(
            self,
            text="Payment History",
            font=("Arial", 20, "bold"),
            text_color="#172554"
        ).pack(anchor="w", pady=10)

        table_frame = ctk.CTkFrame(self, fg_color="white")
        table_frame.pack(fill="both", expand=True, padx=5, pady=5)

        columns = (
            "ID", "Booking ID", "Customer",
            "Amount", "Method", "Date"
        )

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        for col in columns:
            self.table.heading(col, text=col)
            self.table.column(col, width=120, anchor="center")

        self.table.pack(
            fill="both", expand=True, padx=10, pady=10
        )

    def load_bookings(self):

        conn = self.connect_db()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT b.id, c.name, r.room_number, b.total_price
            FROM bookings b
            LEFT JOIN customers c ON b.customer_id = c.id
            LEFT JOIN rooms r ON b.room_id = r.id
            WHERE b.status IN ('Booked', 'Checked-in')
            ORDER BY b.id DESC
        """)

        self.bookings = cursor.fetchall()
        conn.close()

        self.booking_map = {}

        values = []

        for booking in self.bookings:
            booking_id, customer, room, total = booking

            label = (
                f"Booking #{booking_id} - "
                f"{customer} - Room {room}"
            )

            self.booking_map[label] = booking_id
            values.append(label)

        if values:
            self.booking_menu.configure(values=values)
            self.booking_menu.set(values[0])
            self.update_balance(values[0])
        else:
            self.booking_menu.configure(values=["No bookings"])
            self.booking_menu.set("No bookings")
            self.balance_label.configure(
                text="No active bookings"
            )

    def update_balance(self, selected=None):

        if not selected:
            selected = self.booking_menu.get()

        if selected not in self.booking_map:
            return

        booking_id = self.booking_map[selected]

        conn = self.connect_db()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT total_price
            FROM bookings
            WHERE id = ?
        """, (booking_id,))

        result = cursor.fetchone()

        cursor.execute("""
            SELECT COALESCE(SUM(amount), 0)
            FROM payments
            WHERE booking_id = ?
        """, (booking_id,))

        paid = cursor.fetchone()[0]
        conn.close()

        total = float(result[0] or 0)
        remaining = total - paid

        self.balance_label.configure(
            text=(
                f"Total: {total:.2f} | "
                f"Paid: {paid:.2f} | "
                f"Remaining: {remaining:.2f}"
            )
        )

    def add_payment(self):

        selected = self.booking_menu.get()

        if selected not in self.booking_map:
            messagebox.showwarning(
                "Warning", "Please select a booking!"
            )
            return

        try:
            amount = float(self.amount_entry.get())
        except ValueError:
            messagebox.showerror(
                "Error", "Enter a valid payment amount!"
            )
            return

        if amount <= 0:
            messagebox.showerror(
                "Error", "Amount must be greater than zero!"
            )
            return

        booking_id = self.booking_map[selected]
        method = self.method_menu.get()

        conn = self.connect_db()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT total_price
            FROM bookings
            WHERE id = ?
        """, (booking_id,))

        result = cursor.fetchone()

        if result is None:
            conn.close()
            messagebox.showerror(
                "Error", "Booking not found!"
            )
            return

        total = float(result[0] or 0)

        cursor.execute("""
            SELECT COALESCE(SUM(amount), 0)
            FROM payments
            WHERE booking_id = ?
        """, (booking_id,))

        paid = float(cursor.fetchone()[0])
        remaining = total - paid

        if amount > remaining:
            conn.close()
            messagebox.showerror(
                "Error",
                f"Payment exceeds remaining balance: {remaining:.2f}"
            )
            return

        cursor.execute("""
            INSERT INTO payments (
                booking_id, amount,
                payment_method, payment_date, note
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            booking_id,
            amount,
            method,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            ""
        ))

        conn.commit()
        conn.close()

        self.amount_entry.delete(0, "end")

        messagebox.showinfo(
            "Success", "Payment added successfully!"
        )

        self.update_balance(selected)
        self.load_payments()

    def load_payments(self):

        for item in self.table.get_children():
            self.table.delete(item)

        conn = self.connect_db()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT p.id, p.booking_id, c.name,
                   p.amount, p.payment_method, p.payment_date
            FROM payments p
            LEFT JOIN bookings b ON p.booking_id = b.id
            LEFT JOIN customers c ON b.customer_id = c.id
            ORDER BY p.id DESC
        """)

        for payment in cursor.fetchall():
            self.table.insert("", "end", values=payment)

        conn.close()

    def refresh(self):
        self.load_bookings()
        self.load_payments()
