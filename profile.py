
import customtkinter as ctk
import sqlite3
import hashlib
from tkinter import messagebox


def hash_password(password):
    return hashlib.sha256(
        password.encode("utf-8")
    ).hexdigest()


class ProfilePage(ctk.CTkFrame):

    def __init__(self, parent):

        super().__init__(parent, fg_color="#F4F6FA")

        self.pack(fill="both", expand=True, padx=25, pady=25)

        ctk.CTkLabel(
            self,
            text="ADMIN PROFILE",
            font=("Arial", 28, "bold"),
            text_color="#172554"
        ).pack(pady=20)

        self.username = ctk.CTkEntry(
            self,
            width=350,
            height=45,
            placeholder_text="Username"
        )
        self.username.pack(pady=10)

        self.username.insert(0, "admin")
        self.username.configure(state="disabled")

        self.old_password = ctk.CTkEntry(
            self,
            width=350,
            height=45,
            placeholder_text="Old Password",
            show="*"
        )
        self.old_password.pack(pady=10)

        self.new_password = ctk.CTkEntry(
            self,
            width=350,
            height=45,
            placeholder_text="New Password",
            show="*"
        )
        self.new_password.pack(pady=10)

        self.confirm_password = ctk.CTkEntry(
            self,
            width=350,
            height=45,
            placeholder_text="Confirm New Password",
            show="*"
        )
        self.confirm_password.pack(pady=10)

        ctk.CTkButton(
            self,
            text="CHANGE PASSWORD",
            width=350,
            height=45,
            command=self.change_password
        ).pack(pady=25)

    def change_password(self):

        old = self.old_password.get()
        new = self.new_password.get()
        confirm = self.confirm_password.get()

        if not old or not new or not confirm:
            messagebox.showwarning(
                "Warning",
                "Please fill in all fields."
            )
            return

        if len(new) < 8:
            messagebox.showwarning(
                "Warning",
                "New password must contain at least 8 characters."
            )
            return

        if new != confirm:
            messagebox.showerror(
                "Error",
                "New passwords do not match."
            )
            return

        conn = sqlite3.connect("hotel.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT password FROM admins WHERE username = ?",
            ("admin",)
        )

        result = cursor.fetchone()

        if not result:
            conn.close()
            messagebox.showerror(
                "Error",
                "Admin account was not found."
            )
            return

        stored_password = result[0]

        # Eski parolni tekshirish
        # Eski bazadagi oddiy parolni ham qo'llab-quvvatlaydi.
        if stored_password not in (
            old,
            hash_password(old)
        ):
            conn.close()
            messagebox.showerror(
                "Error",
                "Old password is incorrect."
            )
            return

        cursor.execute(
            "UPDATE admins SET password = ? WHERE username = ?",
            (hash_password(new), "admin")
        )

        conn.commit()
        conn.close()

        self.old_password.delete(0, "end")
        self.new_password.delete(0, "end")
        self.confirm_password.delete(0, "end")

        messagebox.showinfo(
            "Success",
            "Password successfully changed!"
        )
