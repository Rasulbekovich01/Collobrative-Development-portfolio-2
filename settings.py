
import customtkinter as ctk
import sqlite3
from tkinter import messagebox


class SettingsPage(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent, fg_color="#F4F6FA")
        self.pack(fill="both", expand=True)

        self.create_interface()
        self.load_settings()

    def connect_db(self):
        return sqlite3.connect("hotel.db")

    def create_interface(self):

        ctk.CTkLabel(
            self,
            text="Hotel Settings",
            font=("Arial", 28, "bold"),
            text_color="#172554"
        ).pack(anchor="w", pady=20)

        form = ctk.CTkFrame(
            self,
            fg_color="white",
            corner_radius=15
        )
        form.pack(fill="x", padx=10, pady=10)

        fields = [
            ("Hotel Name", "hotel_name"),
            ("Phone Number", "phone"),
            ("Address", "address"),
            ("Email", "email")
        ]

        self.entries = {}

        for i, (label, key) in enumerate(fields):

            ctk.CTkLabel(
                form,
                text=label,
                font=("Arial", 15, "bold"),
                text_color="#172554"
            ).grid(
                row=i,
                column=0,
                padx=20,
                pady=15,
                sticky="w"
            )

            entry = ctk.CTkEntry(
                form,
                width=350,
                height=40,
                placeholder_text=f"Enter {label}"
            )
            entry.grid(
                row=i,
                column=1,
                padx=20,
                pady=15
            )

            self.entries[key] = entry

        ctk.CTkButton(
            form,
            text="Save Settings",
            width=200,
            height=45,
            fg_color="#16A34A",
            hover_color="#15803D",
            command=self.save_settings
        ).grid(
            row=4,
            column=1,
            padx=20,
            pady=25,
            sticky="e"
        )

        ctk.CTkLabel(
            self,
            text="Appearance Mode",
            font=("Arial", 20, "bold"),
            text_color="#172554"
        ).pack(anchor="w", pady=(25, 10))

        self.appearance = ctk.CTkOptionMenu(
            self,
            values=["Light", "Dark", "System"],
            command=self.change_appearance
        )
        self.appearance.pack(anchor="w", padx=10)

        self.appearance.set("Light")

    def load_settings(self):

        conn = self.connect_db()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT hotel_name, phone, address, email
            FROM settings
            WHERE id = 1
        """)

        data = cursor.fetchone()
        conn.close()

        if data:
            keys = ["hotel_name", "phone", "address", "email"]

            for key, value in zip(keys, data):
                self.entries[key].insert(0, value or "")

    def save_settings(self):

        values = {
            key: entry.get().strip()
            for key, entry in self.entries.items()
        }

        if not values["hotel_name"]:
            messagebox.showwarning(
                "Warning",
                "Hotel name cannot be empty!",
                parent=self
            )
            return

        conn = self.connect_db()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE settings
            SET hotel_name = ?,
                phone = ?,
                address = ?,
                email = ?
            WHERE id = 1
        """, (
            values["hotel_name"],
            values["phone"],
            values["address"],
            values["email"]
        ))

        conn.commit()
        conn.close()

        messagebox.showinfo(
            "Success",
            "Settings saved successfully!",
            parent=self
        )

    def change_appearance(self, choice):

        ctk.set_appearance_mode(choice.lower())
