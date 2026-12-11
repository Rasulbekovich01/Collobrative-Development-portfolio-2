
import customtkinter as ctk
import sqlite3
from tkinter import ttk, messagebox


class CustomersPage(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent, fg_color="#F4F6FA")
        self.pack(fill="both", expand=True)

        self.create_interface()
        self.load_customers()

    def connect_db(self):
        return sqlite3.connect("hotel.db")

    def create_interface(self):

        ctk.CTkLabel(
            self,
            text="Customer Management",
            font=("Arial", 28, "bold"),
            text_color="#172554"
        ).pack(anchor="w", pady=15)

        form = ctk.CTkFrame(self, fg_color="white")
        form.pack(fill="x", pady=10)

        self.name = ctk.CTkEntry(
            form, placeholder_text="Full Name", width=200
        )
        self.name.grid(row=0, column=0, padx=10, pady=15)

        self.phone = ctk.CTkEntry(
            form, placeholder_text="Phone Number", width=200
        )
        self.phone.grid(row=0, column=1, padx=10, pady=15)

        self.email = ctk.CTkEntry(
            form, placeholder_text="Email Address", width=200
        )
        self.email.grid(row=0, column=2, padx=10, pady=15)

        buttons = ctk.CTkFrame(self, fg_color="transparent")
        buttons.pack(fill="x", pady=10)

        ctk.CTkButton(
            buttons, text="Add Customer",
            command=self.add_customer
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            buttons, text="Update",
            fg_color="#D97706",
            hover_color="#B45309",
            command=self.update_customer
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            buttons, text="Delete",
            fg_color="#DC2626",
            hover_color="#B91C1C",
            command=self.delete_customer
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            buttons, text="Clear",
            fg_color="#64748B",
            command=self.clear_fields
        ).pack(side="left", padx=5)

        self.search = ctk.CTkEntry(
            buttons,
            placeholder_text="Search customer...",
            width=220
        )
        self.search.pack(side="right", padx=5)

        ctk.CTkButton(
            buttons,
            text="Search",
            width=90,
            command=self.search_customer
        ).pack(side="right", padx=5)

        table_frame = ctk.CTkFrame(self, fg_color="white")
        table_frame.pack(fill="both", expand=True, pady=10)

        columns = ("ID", "Full Name", "Phone", "Email")

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        for col in columns:
            self.table.heading(col, text=col)
            self.table.column(
                col, width=180, anchor="center"
            )

        self.table.pack(
            fill="both", expand=True, padx=10, pady=10
        )

        self.table.bind(
            "<<TreeviewSelect>>", self.select_customer
        )

    def load_customers(self):

        for item in self.table.get_children():
            self.table.delete(item)

        conn = self.connect_db()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, name, phone, email
            FROM customers ORDER BY id DESC
        """)

        for customer in cursor.fetchall():
            self.table.insert("", "end", values=customer)

        conn.close()

    def add_customer(self):

        name = self.name.get().strip()
        phone = self.phone.get().strip()
        email = self.email.get().strip()

        if not name or not phone:
            messagebox.showwarning(
                "Warning", "Name and phone are required!"
            )
            return

        conn = self.connect_db()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO customers (name, phone, email)
            VALUES (?, ?, ?)
        """, (name, phone, email))

        conn.commit()
        conn.close()

        self.load_customers()
        self.clear_fields()

        messagebox.showinfo(
            "Success", "Customer added successfully!"
        )

    def select_customer(self, event):

        selected = self.table.selection()

        if not selected:
            return

        values = self.table.item(
            selected[0], "values"
        )

        self.selected_id = values[0]

        self.name.delete(0, "end")
        self.name.insert(0, values[1])

        self.phone.delete(0, "end")
        self.phone.insert(0, values[2])

        self.email.delete(0, "end")
        self.email.insert(0, values[3])

    def update_customer(self):

        if not hasattr(self, "selected_id"):
            messagebox.showwarning(
                "Warning", "Select a customer first!"
            )
            return

        name = self.name.get().strip()
        phone = self.phone.get().strip()
        email = self.email.get().strip()

        if not name or not phone:
            messagebox.showwarning(
                "Warning", "Name and phone are required!"
            )
            return

        conn = self.connect_db()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE customers
            SET name=?, phone=?, email=?
            WHERE id=?
        """, (name, phone, email, self.selected_id))

        conn.commit()
        conn.close()

        self.load_customers()
        self.clear_fields()

        messagebox.showinfo(
            "Success", "Customer updated!"
        )

    def delete_customer(self):

        if not hasattr(self, "selected_id"):
            messagebox.showwarning(
                "Warning", "Select a customer first!"
            )
            return

        if messagebox.askyesno(
            "Confirm", "Delete this customer?"
        ):
            conn = self.connect_db()
            cursor = conn.cursor()

            cursor.execute(
                "DELETE FROM customers WHERE id=?",
                (self.selected_id,)
            )

            conn.commit()
            conn.close()

            self.load_customers()
            self.clear_fields()

            messagebox.showinfo(
                "Success", "Customer deleted!"
            )

    def search_customer(self):

        keyword = self.search.get().strip()

        for item in self.table.get_children():
            self.table.delete(item)

        conn = self.connect_db()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, name, phone, email
            FROM customers
            WHERE name LIKE ? OR phone LIKE ?
            ORDER BY id DESC
        """, (f"%{keyword}%", f"%{keyword}%"))

        for customer in cursor.fetchall():
            self.table.insert("", "end", values=customer)

        conn.close()

    def clear_fields(self):

        self.name.delete(0, "end")
        self.phone.delete(0, "end")
        self.email.delete(0, "end")

        if hasattr(self, "selected_id"):
            del self.selected_id

        self.table.selection_remove(
            self.table.selection()
        )
