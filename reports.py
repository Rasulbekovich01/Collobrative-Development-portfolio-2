
import customtkinter as ctk
import sqlite3


class ReportsPage(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent, fg_color="#F4F6FA")
        self.pack(fill="both", expand=True)

        self.create_interface()
        self.load_statistics()

    def connect_db(self):
        return sqlite3.connect("hotel.db")

    def create_interface(self):

        ctk.CTkLabel(
            self,
            text="Reports & Statistics",
            font=("Arial", 28, "bold"),
            text_color="#172554"
        ).pack(anchor="w", pady=20)

        self.stats_frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        self.stats_frame.pack(fill="x", pady=20)

        self.cards = {}

        items = [
            ("rooms", "Total Rooms"),
            ("customers", "Total Customers"),
            ("bookings", "Total Bookings"),
            ("revenue", "Total Revenue"),
            ("debt", "Outstanding Debt")
        ]

        for i, (key, title) in enumerate(items):

            card = ctk.CTkFrame(
                self.stats_frame,
                fg_color="white",
                corner_radius=15,
                width=180,
                height=130
            )
            card.grid(
                row=i // 3,
                column=i % 3,
                padx=10,
                pady=10,
                sticky="nsew"
            )
            card.grid_propagate(False)

            ctk.CTkLabel(
                card,
                text=title,
                font=("Arial", 14),
                text_color="#64748B"
            ).pack(pady=(20, 10))

            value = ctk.CTkLabel(
                card,
                text="0",
                font=("Arial", 25, "bold"),
                text_color="#172554"
            )
            value.pack()

            self.cards[key] = value

        self.stats_frame.grid_columnconfigure(
            (0, 1, 2), weight=1
        )

        ctk.CTkLabel(
            self,
            text="Booking Status Statistics",
            font=("Arial", 21, "bold"),
            text_color="#172554"
        ).pack(anchor="w", pady=20)

        self.status_label = ctk.CTkLabel(
            self,
            text="Loading...",
            font=("Arial", 16),
            text_color="#334155",
            justify="left"
        )
        self.status_label.pack(anchor="w", pady=10)

        ctk.CTkButton(
            self,
            text="Refresh Statistics",
            width=180,
            height=40,
            command=self.load_statistics
        ).pack(anchor="w", pady=20)

    def load_statistics(self):

        conn = self.connect_db()
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM rooms")
        rooms = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM customers")
        customers = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM bookings")
        bookings = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COALESCE(SUM(amount), 0)
            FROM payments
        """)
        revenue = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COALESCE(SUM(
                CASE
                    WHEN b.status != 'Cancelled'
                    THEN b.total_price -
                        COALESCE(p.paid, 0)
                    ELSE 0
                END
            ), 0)
            FROM bookings b
            LEFT JOIN (
                SELECT booking_id, SUM(amount) AS paid
                FROM payments
                GROUP BY booking_id
            ) p ON b.id = p.booking_id
        """)
        debt = cursor.fetchone()[0]

        cursor.execute("""
            SELECT status, COUNT(*)
            FROM bookings
            GROUP BY status
        """)
        statuses = cursor.fetchall()

        conn.close()

        self.cards["rooms"].configure(text=str(rooms))
        self.cards["customers"].configure(text=str(customers))
        self.cards["bookings"].configure(text=str(bookings))
        self.cards["revenue"].configure(text=f"{revenue:.2f}")
        self.cards["debt"].configure(text=f"{debt:.2f}")

        if statuses:
            text = "\n".join(
                f"{status}: {count}"
                for status, count in statuses
            )
        else:
            text = "No booking data available."

        self.status_label.configure(text=text)
