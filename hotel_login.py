import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from PIL import Image, ImageTk
import mysql.connector
from datetime import datetime, date

# === MySQL Connection ===
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="hotel"
)
cursor = conn.cursor()

# === Themed Calculator ===
def open_calculator():
    calc_win = tk.Toplevel()
    calc_win.title("Calculator")
    calc_win.geometry("300x400")
    calc_win.configure(bg="white")

    entry_var = tk.StringVar()
    entry = tk.Entry(calc_win, textvariable=entry_var, font=("Arial", 20), bd=10, relief="ridge", justify="right")
    entry.pack(fill="both", ipadx=8, ipady=8, padx=10, pady=10)

    def press(key):
        entry_var.set(entry_var.get() + str(key))

    def clear():
        entry_var.set("")

    def equal():
        try:
            entry_var.set(str(eval(entry_var.get())))
        except:
            entry_var.set("Error")

    buttons = [['7', '8', '9', '/'],
               ['4', '5', '6', '*'],
               ['1', '2', '3', '-'],
               ['C', '0', '=', '+']]

    for row in buttons:
        frame = tk.Frame(calc_win, bg="white")
        frame.pack(expand=True, fill='both')
        for char in row:
            action = lambda x=char: press(x) if x not in ['C', '='] else clear() if x == 'C' else equal()
            tk.Button(frame, text=char, font=("Arial", 16), bg="lightblue", fg="black", command=action).pack(side="left", expand=True, fill="both", padx=2, pady=2)

# === Dashboard ===
def open_dashboard():
    def cleanup_past_bookings():
        today = date.today()
        cursor.execute("DELETE FROM bookings WHERE check_out < %s", (today,))
        conn.commit()
        cursor.execute("DELETE FROM customers WHERE id NOT IN (SELECT DISTINCT customer_id FROM bookings)")
        conn.commit()

    cleanup_past_bookings()

    dashboard = tk.Toplevel()
    dashboard.title("Ocien View(Booking)")
    dashboard.geometry("1000x650")

    menubar = tk.Menu(dashboard)
    dashboard.config(menu=menubar)

    menu_menu = tk.Menu(menubar, tearoff=0)
    menu_menu.add_command(label="Booking", command=lambda: None)
    menu_menu.add_command(label="Calculator", command=open_calculator)
    menu_menu.add_separator()
    menu_menu.add_command(label="Exit", command=dashboard.destroy)
    menubar.add_cascade(label="Menu", menu=menu_menu)

    tk.Label(dashboard, text="Customer & Room Booking Details", font=("Arial", 18, "bold")).pack(pady=10)

    form_frame = tk.Frame(dashboard)
    form_frame.pack(pady=10)

    id_proof_options = ["Aadhar Card", "Passport", "Birth Certificate", "Voter ID", "Driving License"]

    # Customer Info
    tk.Label(form_frame, text="Name:").grid(row=0, column=0, padx=10, pady=5, sticky="w")
    name_entry = ttk.Entry(form_frame, width=40)
    name_entry.grid(row=0, column=1, padx=10, pady=5)

    tk.Label(form_frame, text="Gender:").grid(row=1, column=0, padx=10, pady=5, sticky="w")
    gender_entry = ttk.Combobox(form_frame, values=["Male", "Female", "Other"], width=37)
    gender_entry.grid(row=1, column=1, padx=10, pady=5)
    gender_entry.current(0)

    tk.Label(form_frame, text="Mobile:").grid(row=2, column=0, padx=10, pady=5, sticky="w")
    mobile_entry = ttk.Entry(form_frame, width=40)
    mobile_entry.grid(row=2, column=1, padx=10, pady=5)

    tk.Label(form_frame, text="Email:").grid(row=3, column=0, padx=10, pady=5, sticky="w")
    email_entry = ttk.Entry(form_frame, width=40)
    email_entry.grid(row=3, column=1, padx=10, pady=5)

    tk.Label(form_frame, text="ID Proof Type:").grid(row=5, column=0, padx=10, pady=5, sticky="w")
    id_proof_entry = ttk.Combobox(form_frame, values=id_proof_options, width=37)
    id_proof_entry.grid(row=5, column=1, padx=10, pady=5)
    id_proof_entry.set("Aadhar Card")

    tk.Label(form_frame, text="Address:").grid(row=6, column=0, padx=10, pady=5, sticky="w")
    address_entry = ttk.Entry(form_frame, width=40)
    address_entry.grid(row=6, column=1, padx=10, pady=5)

    # Booking Info
    tk.Label(form_frame, text="Price (₹):").grid(row=0, column=2, padx=10, pady=5, sticky="w")
    price_var = tk.IntVar()
    price_scale = tk.Scale(form_frame, from_=1000, to=5000, orient="horizontal", variable=price_var, length=200)
    price_scale.grid(row=0, column=3, padx=10, pady=5)
    price_var.set(1000)

    tk.Label(form_frame, text="Room Type:").grid(row=1, column=2, padx=10, pady=5, sticky="w")
    room_type_var = tk.StringVar()
    room_type_entry = ttk.Entry(form_frame, textvariable=room_type_var, width=40, state="readonly")
    room_type_entry.grid(row=1, column=3, padx=10, pady=5)
    room_type_var.set("Single")

    tk.Label(form_frame, text="Check-in Date:").grid(row=2, column=2, padx=10, pady=5, sticky="w")
    checkin_entry = DateEntry(form_frame, width=39, background="darkblue", foreground="white", date_pattern="yyyy-mm-dd")
    checkin_entry.grid(row=2, column=3, padx=10, pady=5)

    tk.Label(form_frame, text="Check-out Date:").grid(row=3, column=2, padx=10, pady=5, sticky="w")
    checkout_entry = DateEntry(form_frame, width=39, background="darkblue", foreground="white", date_pattern="yyyy-mm-dd")
    checkout_entry.grid(row=3, column=3, padx=10, pady=5)

    def update_room_type(value):
        try:
            price = price_var.get()
            checkin = datetime.strptime(checkin_entry.get(), "%Y-%m-%d")
            checkout = datetime.strptime(checkout_entry.get(), "%Y-%m-%d")
            days = max(1, (checkout - checkin).days)
            min_price = 1000 * days
            max_price = 5000 * days
            single_upper = min_price * 1.2
            double_upper = (min_price + max_price) // 2

            if price <= single_upper:
                room_type_var.set("Single")
            elif single_upper < price <= double_upper:
                room_type_var.set("Double")
            else:
                room_type_var.set("Suite")
        except:
            room_type_var.set("Single")

    def adjust_price_range(*args):
        try:
            checkin = datetime.strptime(checkin_entry.get(), "%Y-%m-%d")
            checkout = datetime.strptime(checkout_entry.get(), "%Y-%m-%d")
            diff_days = max(1, (checkout - checkin).days)
            min_price = 1000 * diff_days
            max_price = 5000 * diff_days

            price_scale.config(from_=min_price, to=max_price)
            price_var.set(min_price)
            update_room_type(price_var.get())
        except:
            pass

    checkin_entry.bind("<<DateEntrySelected>>", adjust_price_range)
    checkout_entry.bind("<<DateEntrySelected>>", adjust_price_range)
    price_scale.config(command=update_room_type)

    def validate_booking_details():
        name = name_entry.get()
        gender = gender_entry.get()
        mobile = mobile_entry.get()
        email = email_entry.get()
        id_proof = id_proof_entry.get()
        address = address_entry.get()
        checkin = checkin_entry.get()
        checkout = checkout_entry.get()

        if not all([name, gender, mobile, email, id_proof, address, checkin, checkout]):
            messagebox.showerror("Error", "Please fill all fields.")
            return False
        if not mobile.isdigit():
            messagebox.showerror("Error", "Invalid mobile number.")
            return False
        return True

    def book_room():
        if not validate_booking_details():
            return

        name = name_entry.get()
        gender = gender_entry.get()
        mobile = mobile_entry.get()
        email = email_entry.get()
        id_proof = id_proof_entry.get()
        address = address_entry.get()
        room_type = room_type_var.get()
        price = price_var.get()
        checkin = checkin_entry.get()
        checkout = checkout_entry.get()

        try:
            checkin_date = datetime.strptime(checkin, "%Y-%m-%d").date()
            checkout_date = datetime.strptime(checkout, "%Y-%m-%d").date()

            cursor.execute(""" 
                SELECT r.room_number FROM rooms r 
                WHERE r.room_type = %s
                AND r.room_number NOT IN 
                (SELECT room_number FROM bookings WHERE check_in <= %s AND check_out >= %s)
            """, (room_type, checkout_date, checkin_date))

            available_rooms = cursor.fetchall()

            if not available_rooms:
                messagebox.showerror("Booking Error", "No available rooms for the selected dates.")
                return

            room_number = available_rooms[0][0]

            cursor.execute("""
                INSERT INTO bookings (customer_name, gender, mobile, email, id_proof, address, room_number, room_type, price, check_in, check_out)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (name, gender, mobile, email, id_proof, address, room_number, room_type, price, checkin_date, checkout_date))

            conn.commit()
            messagebox.showinfo("Booking Successful", f"Room booked successfully! Room number: {room_number}")

        except mysql.connector.Error as e:
            messagebox.showerror("Database Error", f"Error: {e}")


    tk.Button(dashboard, text="Book Room", command=book_room, bg="green", fg="white").pack(pady=10)

# === Bill Window ===
def show_bill_window(name, room_number, room_type, checkin, checkout, price):
    bill_win = tk.Toplevel()
    bill_win.title("Booking Bill")
    bill_win.geometry("400x400")

    tk.Label(bill_win, text="Booking Bill", font=("Arial", 16, "bold")).pack(pady=10)

    bill_info = f"""
    Name: {name}
    Room Number: {room_number}
    Room Type: {room_type}
    Check-in: {checkin}
    Check-out: {checkout}
    Total Price: ₹{price}
    """
    tk.Label(bill_win, text=bill_info, font=("Arial", 12)).pack(pady=10)

    tk.Button(bill_win, text="Close", command=bill_win.destroy, bg="blue", fg="white").pack(pady=20)

# === Login / Signup ===
def login():
    email = email_entry.get()
    password = password_entry.get()
    if not email or not password:
        messagebox.showerror("Error", "All fields required!")
        return

    cursor.execute("SELECT * FROM users WHERE email = %s AND password = %s", (email, password))
    if cursor.fetchone():
        messagebox.showinfo("Success", "Login Successful!")
        open_dashboard()
    else:
        messagebox.showerror("Error", "Invalid credentials!")

def signup():
    email = signup_email_entry.get()  # Use signup_email_entry
    password = signup_password_entry.get()  # Use signup_password_entry
    if not email or not password:
        messagebox.showerror("Error", "All fields required!")
        return

    cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
    if cursor.fetchone():
        messagebox.showerror("Error", "Email already registered!")
        return

    cursor.execute("INSERT INTO users (email, password) VALUES (%s, %s)", (email, password))
    conn.commit()
    messagebox.showinfo("Success", "Signup successful!")

# === Login Window with Signup and Background ===
def open_login_window():
    root = tk.Tk()
    root.title("Hotel Login")
    root.geometry("600x400")

    # Load background image
    bg_img = Image.open("hotel.jpg")
    bg_img = bg_img.resize((600, 400))
    bg_photo = ImageTk.PhotoImage(bg_img)

    bg_label = tk.Label(root, image=bg_photo)
    bg_label.place(x=0, y=0, relwidth=1, relheight=1)

    container = tk.Frame(root, bg="white", bd=2)
    container.place(relx=0.5, rely=0.5, anchor="center")

    tk.Label(container, text="Email:", bg="white", font=("Arial", 12)).grid(row=0, column=0, padx=10, pady=10)
    email_entry = ttk.Entry(container, width=30)
    email_entry.grid(row=0, column=1)

    tk.Label(container, text="Password:", bg="white", font=("Arial", 12)).grid(row=1, column=0, padx=10, pady=10)
    password_entry = ttk.Entry(container, width=30, show="*")
    password_entry.grid(row=1, column=1)

    def login():
        email = email_entry.get()
        password = password_entry.get()
        cursor.execute("SELECT * FROM users WHERE email = %s AND password = %s", (email, password))
        if cursor.fetchone():
            root.destroy()
            open_dashboard()
        else:
            messagebox.showerror("Login Failed", "Invalid email or password")

    def signup():
        email = email_entry.get()
        password = password_entry.get()
        if not email or not password:
            messagebox.showwarning("Input Error", "Please enter both email and password.")
            return
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        if cursor.fetchone():
            messagebox.showwarning("Signup Failed", "Email already exists.")
            return
        cursor.execute("INSERT INTO users (email, password) VALUES (%s, %s)", (email, password))
        conn.commit()
        messagebox.showinfo("Signup Success", "Account created! You can now log in.")

    tk.Button(container, text="Login", command=login, bg="#007bff", fg="white", font=("Arial", 12)).grid(row=2, column=0, pady=20)
    tk.Button(container, text="Signup", command=signup, bg="#28a745", fg="white", font=("Arial", 12)).grid(row=2, column=1, pady=20)

    root.mainloop()

open_login_window()
