import customtkinter as ctk
import sqlite3
import webbrowser
from tkinter import messagebox

# -------------------- BASIC SETTINGS --------------------

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.title("SheVault - Women's Safety")
app.geometry("950x650")

# -------------------- DATABASE --------------------

conn = sqlite3.connect("safeher.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS contacts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT NOT NULL UNIQUE
)
""")
conn.commit()

# -------------------- COMMON FUNCTIONS --------------------

current_page = None


def clear_page():
    global current_page

    if current_page:
        current_page.destroy()

    current_page = ctk.CTkFrame(app)
    current_page.pack(fill="both", expand=True, padx=20, pady=20)


def page_heading(title, subtitle):
    ctk.CTkLabel(
        current_page, text=title, font=("Arial", 26, "bold")
    ).pack(anchor="w", pady=(5, 3))

    ctk.CTkLabel(
        current_page, text=subtitle, font=("Arial", 14)
    ).pack(anchor="w", pady=(0, 20))


def get_contacts():
    cursor.execute("SELECT id, name, phone FROM contacts ORDER BY id DESC")
    return cursor.fetchall()


# -------------------- LOCATION / GOOGLE MAPS --------------------

def show_location():
    # Opens Google Maps directly when the user clicks My Location.
    webbrowser.open("https://www.google.com/maps")


# -------------------- DASHBOARD --------------------

def show_dashboard():
    clear_page()
    page_heading("Welcome to SheVault", "")

    contacts = get_contacts()

    ctk.CTkLabel(
        current_page,
        text=f"Trusted contacts saved: {len(contacts)}",
        font=("Arial", 18, "bold")
    ).pack(anchor="w", pady=12)

    ctk.CTkLabel(
        current_page,
        text="Quick Actions",
        font=("Arial", 16, "bold")
    ).pack(anchor="w", pady=(15, 8))

    # Show only the action not already available in the left menu, plus SOS.
    ctk.CTkButton(
        current_page,
        text="Add Trusted Contact",
        command=add_contact_window,
        width=220,
        height=40
    ).pack(anchor="w", pady=7)

    ctk.CTkButton(
        current_page,
        text="Emergency SOS",
        command=sos_alert,
        fg_color="red",
        hover_color="darkred",
        width=220,
        height=40
    ).pack(anchor="w", pady=7)

# -------------------- TRUSTED CONTACTS --------------------

def add_contact_window():
    window = ctk.CTkToplevel(app)
    window.title("Add Trusted Contact")
    window.geometry("350x260")
    window.grab_set()

    ctk.CTkLabel(window, text="Add Trusted Contact", font=("Arial", 20, "bold")).pack(pady=15)

    name_box = ctk.CTkEntry(window, width=270, placeholder_text="Enter name")
    name_box.pack(pady=8)

    phone_box = ctk.CTkEntry(window, width=270, placeholder_text="Enter phone number")
    phone_box.pack(pady=8)

    def save_contact():
        name = name_box.get().strip()
        phone = phone_box.get().strip()

        if not name or not phone:
            messagebox.showwarning("Missing details", "Enter both name and phone number.", parent=window)
            return

        if not phone.replace("+", "").replace("-", "").replace(" ", "").isdigit():
            messagebox.showwarning("Invalid number", "Enter a valid phone number.", parent=window)
            return

        try:
            cursor.execute(
                "INSERT INTO contacts (name, phone) VALUES (?, ?)",
                (name, phone)
            )
            conn.commit()
            window.destroy()
            show_contacts()
        except sqlite3.IntegrityError:
            messagebox.showwarning("Already exists", "This phone number is already saved.", parent=window)

    ctk.CTkButton(window, text="Save Contact", command=save_contact).pack(pady=15)


def delete_contact(contact_id):
    answer = messagebox.askyesno("Delete Contact", "Do you want to delete this contact?")

    if answer:
        cursor.execute("DELETE FROM contacts WHERE id = ?", (contact_id,))
        conn.commit()
        show_contacts()


def show_contacts():
    clear_page()
    page_heading("Trusted Contacts", "People you may contact in an emergency.")

    ctk.CTkButton(
        current_page, text="Add Trusted Contact", command=add_contact_window
    ).pack(anchor="w", pady=(0, 15))

    contacts = get_contacts()

    if not contacts:
        ctk.CTkLabel(current_page, text="No contacts added yet.").pack(anchor="w")
        return

    for contact_id, name, phone in contacts:
        row = ctk.CTkFrame(current_page)
        row.pack(fill="x", pady=5)

        ctk.CTkLabel(
            row, text=f"{name} - {phone}", font=("Arial", 14)
        ).pack(side="left", padx=10, pady=10)

        ctk.CTkButton(
            row, text="Call", width=65,
            command=lambda number=phone: messagebox.showinfo(
                "Contact number", f"Please call: {number}"
            )
        ).pack(side="right", padx=5, pady=5)

        ctk.CTkButton(
            row, text="Delete", width=65, fg_color="red",
            command=lambda cid=contact_id: delete_contact(cid)
        ).pack(side="right", padx=5, pady=5)


# -------------------- SOS --------------------

def sos_alert():
    contacts = get_contacts()

    if not contacts:
        messagebox.showwarning(
            "No trusted contacts",
            "Please add at least one trusted contact before using SOS."
        )
        return

    confirm = messagebox.askyesno(
        "Emergency SOS",
        "Do you want to activate the SOS demo?"
    )

    if confirm:
        names = ", ".join(contact[1] for contact in contacts)

        messagebox.showinfo(
            "SOS Demo Activated",
            "SOS demo activated.\n\n"
            f"Trusted contacts: {names}\n\n"
            "This is only a project demonstration. "
            "No call or emergency message is actually sent."
        )


# -------------------- SAFETY TIPS --------------------

def show_safety_tips():
    clear_page()
    page_heading("Safety Tips", "Simple habits that can help you stay aware.")

    tips = [
        "Keep your phone charged and accessible.",
        "Tell someone you trust where you are going.",
        "Check the vehicle and driver details before entering a cab.",
        "Stay aware of your surroundings.",
        "Avoid sharing personal information with strangers.",
        "If you feel unsafe, move towards a public place."
    ]

    for number, tip in enumerate(tips, start=1):
        ctk.CTkLabel(
            current_page, text=f"{number}. {tip}", font=("Arial", 15),
            wraplength=700, justify="left"
        ).pack(anchor="w", pady=9)


# -------------------- LEFT MENU --------------------

menu = ctk.CTkFrame(app, width=190)
menu.pack(side="left", fill="y", padx=10, pady=10)
menu.pack_propagate(False)

ctk.CTkLabel(menu, text="SheVault", font=("Arial", 24, "bold")).pack(pady=25)


def menu_button(text, function):
    ctk.CTkButton(
        menu, text=text, command=function
    ).pack(fill="x", padx=10, pady=7)


menu_button("Dashboard", show_dashboard)
menu_button("Trusted Contacts", show_contacts)
menu_button("My Location", show_location)
menu_button("Safety Tips", show_safety_tips)
menu_button("Emergency SOS", sos_alert)

# -------------------- START APP --------------------

show_dashboard()
app.mainloop()

conn.close()