
import customtkinter as ctk
import sqlite3
from tkinter import messagebox, filedialog
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from datetime import datetime


class InvoicePage(ctk.CTkFrame):

    def __init__(self, parent):

        super().__init__(parent, fg_color="#F4F6FA")

        self.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(
            self,
            text="BOOKING INVOICE",
            font=("Arial", 28, "bold"),
            text_color="#172554"
        ).pack(pady=20)

        self.booking_menu = ctk.CTkOptionMenu(
            self,
            values=["Select Booking"],
            width=300,
            command=self.show_invoice
        )
        self.booking_menu.pack(pady=15)

        self.invoice_text = ctk.CTkTextbox(
            self,
            width=600,
            height=350,
            font=("Arial", 15)
        )
        self.invoice_text.pack(pady=15)

        ctk.CTkButton(
            self,
            text="Save Invoice as PDF",
            width=220,
            height=45,
            command=self.save_pdf
        ).pack(pady=15)

        self.bookings = {}
        self.current_invoice = None

        self.load_bookings()

    def load_bookings(self):

        conn = sqlite3.connect("hotel.db")
        cursor = conn.cursor()

        cursor.execute("""
            SELECT b.id, c.name
            FROM bookings b
            LEFT JOIN customers c
            ON b.customer_id = c.id
            ORDER BY b.id DESC
        """)

        rows = cursor.fetchall()
        conn.close()

        self.bookings = {
            f"Booking #{row[0]} - {row[1] or 'Unknown'}": row[0]
            for row in rows
        }

        values = list(self.bookings.keys())

        if values:
            self.booking_menu.configure(values=values)
            self.booking_menu.set(values[0])
            self.show_invoice(values[0])
        else:
            self.booking_menu.configure(
                values=["No Bookings Found"]
            )
            self.booking_menu.set("No Bookings Found")

    def show_invoice(self, selection):

        if selection not in self.bookings:
            return

        booking_id = self.bookings[selection]

        conn = sqlite3.connect("hotel.db")
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                b.id,
                c.name,
                c.phone,
                r.room_number,
                r.room_type,
                r.price,
                b.check_in,
                b.check_out,
                b.total_price,
                b.status
            FROM bookings b
            LEFT JOIN customers c
                ON b.customer_id = c.id
            LEFT JOIN rooms r
                ON b.room_id = r.id
            WHERE b.id = ?
        """, (booking_id,))

        row = cursor.fetchone()

        cursor.execute("""
            SELECT COALESCE(SUM(amount), 0)
            FROM payments
            WHERE booking_id = ?
        """, (booking_id,))

        paid = cursor.fetchone()[0]
        conn.close()

        if not row:
            return

        remaining = (row[8] or 0) - paid

        self.current_invoice = {
            "booking_id": row[0],
            "customer": row[1] or "Unknown",
            "phone": row[2] or "",
            "room": row[3] or "",
            "room_type": row[4] or "",
            "room_price": row[5] or 0,
            "check_in": row[6] or "",
            "check_out": row[7] or "",
            "total": row[8] or 0,
            "status": row[9] or "",
            "paid": paid,
            "remaining": remaining
        }

        self.invoice_text.delete("1.0", "end")

        self.invoice_text.insert(
            "end",
            f"""
             HOTEL MANAGEMENT SYSTEM
             ==================================

             INVOICE NUMBER: #{row[0]}
             DATE: {datetime.now().strftime('%Y-%m-%d')}

             CUSTOMER INFORMATION
             ----------------------------------
             Name: {row[1] or 'Unknown'}
             Phone: {row[2] or 'Not provided'}

             ROOM INFORMATION
             ----------------------------------
             Room Number: {row[3] or ''}
             Room Type: {row[4] or ''}

             Check-in: {row[6] or ''}
             Check-out: {row[7] or ''}

             PAYMENT INFORMATION
             ----------------------------------
             Total Amount: {row[8] or 0:,.0f}
             Paid Amount: {paid:,.0f}
             Remaining: {remaining:,.0f}

             Booking Status: {row[9] or ''}

             ==================================
             Thank you for choosing our hotel!
            """
        )

    def save_pdf(self):

        if not self.current_invoice:
            messagebox.showwarning(
                "Warning",
                "Please select a booking first."
            )
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF Files", "*.pdf")],
            initialfile=f"Invoice_{self.current_invoice['booking_id']}.pdf"
        )

        if not path:
            return

        data = self.current_invoice

        pdf = canvas.Canvas(path, pagesize=A4)

        width, height = A4

        pdf.setFont("Helvetica-Bold", 22)
        pdf.drawString(50, height - 60, "HOTEL MANAGEMENT SYSTEM")

        pdf.setFont("Helvetica-Bold", 16)
        pdf.drawString(50, height - 110, "BOOKING INVOICE")

        pdf.setFont("Helvetica", 12)

        lines = [
            f"Invoice Number: {data['booking_id']}",
            f"Date: {datetime.now().strftime('%Y-%m-%d')}",
            "",
            "CUSTOMER INFORMATION",
            f"Name: {data['customer']}",
            f"Phone: {data['phone']}",
            "",
            "ROOM INFORMATION",
            f"Room Number: {data['room']}",
            f"Room Type: {data['room_type']}",
            f"Check-in: {data['check_in']}",
            f"Check-out: {data['check_out']}",
            "",
            "PAYMENT INFORMATION",
            f"Total Amount: {data['total']:,.0f}",
            f"Paid Amount: {data['paid']:,.0f}",
            f"Remaining: {data['remaining']:,.0f}",
            f"Booking Status: {data['status']}",
            "",
            "Thank you for choosing our hotel!"
        ]

        y = height - 150

        for line in lines:

            if y < 60:
                pdf.showPage()
                pdf.setFont("Helvetica", 12)
                y = height - 60

            pdf.drawString(50, y, line)
            y -= 25

        pdf.save()

        messagebox.showinfo(
            "Success",
            "Invoice PDF successfully saved!"
        )
