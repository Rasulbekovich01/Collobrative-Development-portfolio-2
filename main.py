
import customtkinter as ctk
import sqlite3
from tkinter import ttk


# DASTUR DIZAYNI
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


# DATABASE
def initialize_database():

    conn = sqlite3.connect("hotel.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS rooms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            room_number TEXT UNIQUE,
            room_type TEXT,
            price REAL,
            status TEXT DEFAULT 'Available'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            phone TEXT,
            email TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER,
            room_id INTEGER,
            check_in TEXT,
            check_out TEXT,
            total_price REAL,
            status TEXT DEFAULT 'Booked'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            booking_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            payment_method TEXT NOT NULL,
            payment_date TEXT NOT NULL,
            note TEXT,
            FOREIGN KEY (booking_id) REFERENCES bookings(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            id INTEGER PRIMARY KEY,
            hotel_name TEXT,
            phone TEXT,
            address TEXT,
            email TEXT
        )
    """)

    cursor.execute("""
        INSERT OR IGNORE INTO settings
        (id, hotel_name, phone, address, email)
        VALUES (1, 'My Hotel', '', '', '')
    """)

    conn.commit()
    conn.close()


# MAIN HOTEL MANAGEMENT SYSTEM
class HotelManagementSystem(ctk.CTkFrame):

    def __init__(self, parent):

        super().__init__(
            parent,
            fg_color="#F4F6FA"
        )

        self.parent = parent

        self.create_sidebar()
        self.create_dashboard()

    # SIDEBAR
    def create_sidebar(self):

        sidebar = ctk.CTkFrame(
            self,
            width=230,
            corner_radius=0,
            fg_color="#172554"
        )

        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        ctk.CTkLabel(
            sidebar,
            text="HOTEL MANAGER",
            font=("Arial", 22, "bold"),
            text_color="white"
        ).pack(pady=(35, 45))

        menu_items = [
            "Dashboard",
            "Rooms",
            "Customers",
            "Bookings",
            "Payments",
            "Reports",
            "Settings",
            "Check-in / Check-out",
            "Invoices"
        ]

        for item in menu_items:

            ctk.CTkButton(
                sidebar,
                text=item,
                anchor="w",
                height=45,
                corner_radius=8,
                fg_color="#172554",
                hover_color="#2563EB",
                text_color="white",
                font=("Arial", 15),
                command=lambda x=item: self.show_page(x)
            ).pack(
                fill="x",
                padx=15,
                pady=5
            )

    # DASHBOARD CONTAINER
    def create_dashboard(self):

        self.content = ctk.CTkFrame(
            self,
            fg_color="#F4F6FA",
            corner_radius=0
        )

        self.content.pack(
            side="right",
            fill="both",
            expand=True,
            padx=15,
            pady=15
        )

        self.show_page("Dashboard")

    # PAGE NAVIGATION
    def show_page(self, page):

        for widget in self.content.winfo_children():
            widget.destroy()

        if page == "Rooms":
            from rooms import RoomsPage
            RoomsPage(self.content)
            return

        elif page == "Customers":
            from customers import CustomersPage
            CustomersPage(self.content)
            return

        elif page == "Bookings":
            from bookings import BookingsPage
            BookingsPage(self.content)
            return

        elif page == "Payments":
            from payments import PaymentsPage
            PaymentsPage(self.content)
            return

        elif page == "Reports":
            from reports import ReportsPage
            ReportsPage(self.content)
            return

        elif page == "Settings":
            from settings import SettingsPage
            SettingsPage(self.content)
            return

        elif page == "Check-in / Check-out":
            from checkin import CheckInPage
            CheckInPage(self.content)
            return

        elif page == "Invoices":
              from invoice import InvoicePage
              InvoicePage(self.content)
              return

        elif page == "Dashboard":
            self.create_dashboard_page()

    # DASHBOARD PAGE
    def create_dashboard_page(self):

        # HEADER
        header = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )
        header.pack(fill="x", padx=20, pady=15)

        ctk.CTkLabel(
            header,
            text="Dashboard",
            font=("Arial", 30, "bold"),
            text_color="#172554"
        ).pack(side="left")

        ctk.CTkButton(
            header,
            text="Refresh",
            width=110,
            height=35,
            command=self.refresh_dashboard
        ).pack(side="right")

        # STATISTICS
        self.stats_frame = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )
        self.stats_frame.pack(fill="x", padx=10)

        cards = [
            ("rooms", "Total Rooms", "#2563EB"),
            ("available", "Available Rooms", "#16A34A"),
            ("booked", "Booked Rooms", "#EA580C"),
            ("customers", "Total Customers", "#7C3AED"),
            ("bookings", "Total Bookings", "#0891B2"),
            ("payments", "Total Payments", "#DB2777")
        ]

        self.stat_labels = {}

        for i, (key, title, color) in enumerate(cards):

            card = ctk.CTkFrame(
                self.stats_frame,
                fg_color="white",
                corner_radius=12
            )

            card.grid(
                row=i // 3,
                column=i % 3,
                padx=10,
                pady=10,
                sticky="nsew"
            )

            ctk.CTkLabel(
                card,
                text=title,
                font=("Arial", 14),
                text_color="gray"
            ).pack(pady=(18, 5))

            value = ctk.CTkLabel(
                card,
                text="0",
                font=("Arial", 27, "bold"),
                text_color=color
            )

            value.pack(pady=(5, 18))

            self.stat_labels[key] = value

        for i in range(3):
            self.stats_frame.grid_columnconfigure(
                i, weight=1
            )

        # RECENT BOOKINGS
        recent_frame = ctk.CTkFrame(
            self.content,
            fg_color="white",
            corner_radius=12
        )

        recent_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )

        ctk.CTkLabel(
            recent_frame,
            text="Recent Bookings",
            font=("Arial", 20, "bold"),
            text_color="#172554"
        ).pack(anchor="w", padx=20, pady=15)

        columns = (
            "ID",
            "Customer",
            "Room",
            "Check In",
            "Check Out",
            "Status"
        )

        self.booking_table = ttk.Treeview(
            recent_frame,
            columns=columns,
            show="headings",
            height=8
        )

        for column in columns:

            self.booking_table.heading(
                column,
                text=column
            )

            self.booking_table.column(
                column,
                width=120,
                anchor="center"
            )

        self.booking_table.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=10
        )

        self.refresh_dashboard()

    # REFRESH DASHBOARD
    def refresh_dashboard(self):

        try:

            conn = sqlite3.connect("hotel.db")
            cursor = conn.cursor()

            # TOTAL ROOMS
            cursor.execute(
                "SELECT COUNT(*) FROM rooms"
            )
            total_rooms = cursor.fetchone()[0]

            # AVAILABLE ROOMS
            cursor.execute("""
                SELECT COUNT(*) FROM rooms
                WHERE status = 'Available'
            """)
            available_rooms = cursor.fetchone()[0]

            # BOOKED ROOMS
            cursor.execute("""
                SELECT COUNT(*) FROM rooms
                WHERE status = 'Booked'
            """)
            booked_rooms = cursor.fetchone()[0]

            # CUSTOMERS
            cursor.execute(
                "SELECT COUNT(*) FROM customers"
            )
            total_customers = cursor.fetchone()[0]

            # BOOKINGS
            cursor.execute(
                "SELECT COUNT(*) FROM bookings"
            )
            total_bookings = cursor.fetchone()[0]

            # PAYMENTS
            cursor.execute("""
                SELECT COALESCE(SUM(amount), 0)
                FROM payments
            """)
            total_payments = cursor.fetchone()[0]

            # UPDATE STATISTICS
            self.stat_labels["rooms"].configure(
                text=str(total_rooms)
            )

            self.stat_labels["available"].configure(
                text=str(available_rooms)
            )

            self.stat_labels["booked"].configure(
                text=str(booked_rooms)
            )

            self.stat_labels["customers"].configure(
                text=str(total_customers)
            )

            self.stat_labels["bookings"].configure(
                text=str(total_bookings)
            )

            self.stat_labels["payments"].configure(
                text=f"{total_payments:,.0f}"
            )

            # CLEAR OLD TABLE DATA
            for item in self.booking_table.get_children():
                self.booking_table.delete(item)

            # LOAD RECENT BOOKINGS
            cursor.execute("""
                SELECT
                    b.id,
                    c.name,
                    r.room_number,
                    b.check_in,
                    b.check_out,
                    b.status
                FROM bookings b
                LEFT JOIN customers c
                    ON b.customer_id = c.id
                LEFT JOIN rooms r
                    ON b.room_id = r.id
                ORDER BY b.id DESC
                LIMIT 10
            """)

            bookings = cursor.fetchall()

            for booking in bookings:

                self.booking_table.insert(
                    "",
                    "end",
                    values=booking
                )

            conn.close()

        except sqlite3.Error as error:

            print("Dashboard Error:", error)


# DIRECT RUN
if __name__ == "__main__":

    initialize_database()

    root = ctk.CTk()
    root.title("Hotel Management System")
    root.geometry("1200x750")
    root.minsize(1000, 650)

    app = HotelManagementSystem(root)
    app.pack(fill="both", expand=True)

    root.mainloop()
