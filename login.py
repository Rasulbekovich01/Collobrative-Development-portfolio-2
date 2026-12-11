
import customtkinter as ctk
from tkinter import messagebox


class LoginWindow(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Hotel Management - Login")
        self.geometry("500x550")
        self.resizable(False, False)
        self.configure(fg_color="#F4F6FA")

        self.create_login()

    def create_login(self):

        self.login_frame = ctk.CTkFrame(
            self,
            width=380,
            height=420,
            corner_radius=20,
            fg_color="white"
        )
        self.login_frame.place(
            relx=0.5, rely=0.5, anchor="center"
        )

        ctk.CTkLabel(
            self.login_frame,
            text="HOTEL MANAGEMENT",
            font=("Arial", 25, "bold"),
            text_color="#172554"
        ).pack(pady=(35, 10))

        ctk.CTkLabel(
            self.login_frame,
            text="Administrator Login",
            font=("Arial", 16),
            text_color="gray"
        ).pack(pady=10)

        self.username = ctk.CTkEntry(
            self.login_frame,
            width=290,
            height=45,
            placeholder_text="Username"
        )
        self.username.pack(pady=15)

        self.password = ctk.CTkEntry(
            self.login_frame,
            width=290,
            height=45,
            placeholder_text="Password",
            show="*"
        )
        self.password.pack(pady=10)

        ctk.CTkButton(
            self.login_frame,
            text="LOGIN",
            width=290,
            height=45,
            fg_color="#2563EB",
            hover_color="#1D4ED8",
            command=self.login
        ).pack(pady=25)

        ctk.CTkLabel(
            self.login_frame,
            text="Hotel Management System v1.0",
            text_color="gray"
        ).pack(pady=10)

    def login(self):

        username = self.username.get().strip()
        password = self.password.get()

        if username == "admin" and password == "12345":

            try:
                import main

                main.initialize_database()

                self.login_frame.destroy()

                self.title("Hotel Management System")
                self.geometry("1200x750")
                self.minsize(1000, 650)
                self.resizable(True, True)

                dashboard = main.HotelManagementSystem(self)
                dashboard.pack(fill="both", expand=True)

            except Exception as error:
                messagebox.showerror(
                    "Error",
                    f"Dashboard ochishda xatolik:\n{error}",
                    parent=self
                )

        else:
            messagebox.showerror(
                "Login Failed",
                "Incorrect username or password!",
                parent=self
            )


if __name__ == "__main__":
    app = LoginWindow()
    app.mainloop()
