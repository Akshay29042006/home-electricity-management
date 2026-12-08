import tkinter as tk
from tkinter import messagebox
import sqlite3
import hashlib
import subprocess
import sys
import os


# =========================================================
# DATABASE
# =========================================================

DB_PATH = os.path.join("database", "electricity.db")


def connect_db():
    os.makedirs("database", exist_ok=True)
    return sqlite3.connect(DB_PATH)


# =========================================================
# PASSWORD HASH
# =========================================================

def hash_password(password):
    return hashlib.sha256(
        password.encode("utf-8")
    ).hexdigest()


# =========================================================
# COLORS
# =========================================================

BG = "#0F172A"
CARD = "#1E293B"
CARD_DARK = "#172033"

TEXT = "#F8FAFC"
MUTED = "#94A3B8"

ACCENT = "#38BDF8"
ACCENT_HOVER = "#0EA5E9"

GREEN = "#22C55E"
RED = "#EF4444"

ENTRY_BG = "#0F172A"
BORDER = "#334155"


# =========================================================
# MAIN WINDOW
# =========================================================

root = tk.Tk()

root.title("Smart Home Electricity Monitor")
root.geometry("1000x620")
root.configure(bg=BG)
root.resizable(False, False)


# =========================================================
# VARIABLES
# =========================================================

show_password = False
register_mode = False


# =========================================================
# HELPERS
# =========================================================

def clear_window():
    for widget in form_frame.winfo_children():
        widget.destroy()


def create_label(parent, text, size=10, color=MUTED, bold=False):
    font_style = ("Segoe UI", size, "bold" if bold else "normal")

    return tk.Label(
        parent,
        text=text,
        font=font_style,
        bg=CARD,
        fg=color
    )


def create_entry(parent, show=None):
    entry = tk.Entry(
        parent,
        font=("Segoe UI", 11),
        bg=ENTRY_BG,
        fg=TEXT,
        insertbackground=TEXT,
        relief="flat",
        bd=0,
        highlightthickness=1,
        highlightbackground=BORDER,
        highlightcolor=ACCENT
    )

    if show:
        entry.config(show=show)

    return entry


def clear_entry(entry):
    entry.delete(0, tk.END)


# =========================================================
# PASSWORD VISIBILITY
# =========================================================

def toggle_password():
    global show_password

    show_password = not show_password

    if show_password:
        password_entry.config(show="")
        show_btn.config(text="Hide")
    else:
        password_entry.config(show="*")
        show_btn.config(text="Show")


# =========================================================
# LOGIN
# =========================================================

def login_user():
    username = username_entry.get().strip()
    password = password_entry.get()

    if username == "":
        messagebox.showwarning(
            "Missing Username",
            "Please enter your username."
        )
        username_entry.focus()
        return

    if password == "":
        messagebox.showwarning(
            "Missing Password",
            "Please enter your password."
        )
        password_entry.focus()
        return

    password_hash = hash_password(password)

    try:
        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT id, username
            FROM users
            WHERE username = ?
            AND password_hash = ?
            """,
            (username, password_hash)
        )

        user = cursor.fetchone()

        conn.close()

        if user:
            user_id = user[0]
            username = user[1]

            root.destroy()

            subprocess.Popen([
                sys.executable,
                "main.py",
                str(user_id),
                username
            ])

        else:
            messagebox.showerror(
                "Login Failed",
                "Invalid username or password."
            )

            password_entry.delete(0, tk.END)
            password_entry.focus()

    except Exception as e:
        messagebox.showerror(
            "Database Error",
            f"Something went wrong.\n\n{e}"
        )


# =========================================================
# REGISTER
# =========================================================

def register_user():
    username = username_entry.get().strip()
    password = password_entry.get()
    confirm_password = confirm_entry.get()

    if username == "":
        messagebox.showwarning(
            "Missing Username",
            "Please enter a username."
        )
        username_entry.focus()
        return

    if len(username) < 3:
        messagebox.showwarning(
            "Invalid Username",
            "Username must contain at least 3 characters."
        )
        username_entry.focus()
        return

    if password == "":
        messagebox.showwarning(
            "Missing Password",
            "Please enter a password."
        )
        password_entry.focus()
        return

    if len(password) < 6:
        messagebox.showwarning(
            "Weak Password",
            "Password must contain at least 6 characters."
        )
        password_entry.focus()
        return

    if password != confirm_password:
        messagebox.showerror(
            "Password Mismatch",
            "Password and confirm password do not match."
        )
        confirm_entry.delete(0, tk.END)
        confirm_entry.focus()
        return

    password_hash = hash_password(password)

    try:
        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO users
            (username, password_hash)
            VALUES (?, ?)
            """,
            (username, password_hash)
        )

        conn.commit()
        conn.close()

        messagebox.showinfo(
            "Registration Successful",
            "Account created successfully!\n\n"
            "You can now login to your account."
        )

        switch_to_login()

    except sqlite3.IntegrityError:
        messagebox.showerror(
            "Username Exists",
            "This username is already registered.\n"
            "Please choose another username."
        )

    except Exception as e:
        messagebox.showerror(
            "Database Error",
            f"Something went wrong.\n\n{e}"
        )


# =========================================================
# SWITCH LOGIN / REGISTER
# =========================================================

def switch_to_register():
    global register_mode

    register_mode = True

    clear_window()

    build_form()


def switch_to_login():
    global register_mode

    register_mode = False

    clear_window()

    build_form()


# =========================================================
# LOGIN / REGISTER FORM
# =========================================================

def build_form():
    global username_entry
    global password_entry
    global confirm_entry
    global show_btn
    global action_button

    # -----------------------------------------
    # Title
    # -----------------------------------------

    if register_mode:
        title_text = "Create Account"
        subtitle_text = "Start monitoring your home electricity"
    else:
        title_text = "Welcome Back"
        subtitle_text = "Login to your electricity dashboard"

    title = tk.Label(
        form_frame,
        text=title_text,
        font=("Segoe UI", 24, "bold"),
        bg=CARD,
        fg=TEXT
    )
    title.pack(
        anchor="w",
        pady=(0, 5)
    )

    subtitle = tk.Label(
        form_frame,
        text=subtitle_text,
        font=("Segoe UI", 10),
        bg=CARD,
        fg=MUTED
    )
    subtitle.pack(
        anchor="w",
        pady=(0, 25)
    )

    # -----------------------------------------
    # Username
    # -----------------------------------------

    username_label = create_label(
        form_frame,
        "USERNAME",
        9,
        MUTED,
        True
    )
    username_label.pack(
        anchor="w",
        pady=(0, 7)
    )

    username_entry = create_entry(form_frame)
    username_entry.pack(
        fill="x",
        ipady=11
    )

    # -----------------------------------------
    # Password
    # -----------------------------------------

    password_label = create_label(
        form_frame,
        "PASSWORD",
        9,
        MUTED,
        True
    )
    password_label.pack(
        anchor="w",
        pady=(20, 7)
    )

    password_container = tk.Frame(
        form_frame,
        bg=CARD
    )
    password_container.pack(
        fill="x"
    )

    password_entry = create_entry(
        password_container,
        "*"
    )
    password_entry.pack(
        side="left",
        fill="x",
        expand=True,
        ipady=11
    )

    show_btn = tk.Button(
        password_container,
        text="Show",
        font=("Segoe UI", 9, "bold"),
        bg=ENTRY_BG,
        fg=ACCENT,
        activebackground=ENTRY_BG,
        activeforeground=ACCENT_HOVER,
        relief="flat",
        bd=0,
        cursor="hand2",
        command=toggle_password
    )
    show_btn.pack(
        side="right",
        padx=(5, 0),
        ipadx=8,
        ipady=7
    )

    # -----------------------------------------
    # Confirm Password
    # -----------------------------------------

    if register_mode:

        confirm_label = create_label(
            form_frame,
            "CONFIRM PASSWORD",
            9,
            MUTED,
            True
        )
        confirm_label.pack(
            anchor="w",
            pady=(20, 7)
        )

        confirm_entry = create_entry(
            form_frame,
            "*"
        )
        confirm_entry.pack(
            fill="x",
            ipady=11
        )

    # -----------------------------------------
    # Main Button
    # -----------------------------------------

    if register_mode:
        button_text = "Create Account"
        button_command = register_user
    else:
        button_text = "Login"
        button_command = login_user

    action_button = tk.Button(
        form_frame,
        text=button_text,
        font=("Segoe UI", 11, "bold"),
        bg=ACCENT,
        fg="#082F49",
        activebackground=ACCENT_HOVER,
        activeforeground="white",
        relief="flat",
        bd=0,
        cursor="hand2",
        command=button_command
    )

    action_button.pack(
        fill="x",
        pady=(28, 18),
        ipady=11
    )

    # -----------------------------------------
    # Switch Text
    # -----------------------------------------

    switch_frame = tk.Frame(
        form_frame,
        bg=CARD
    )
    switch_frame.pack()

    if register_mode:

        tk.Label(
            switch_frame,
            text="Already have an account?",
            font=("Segoe UI", 9),
            bg=CARD,
            fg=MUTED
        ).pack(
            side="left"
        )

        switch_button = tk.Button(
            switch_frame,
            text=" Login",
            font=("Segoe UI", 9, "bold"),
            bg=CARD,
            fg=ACCENT,
            activebackground=CARD,
            activeforeground=ACCENT_HOVER,
            relief="flat",
            bd=0,
            cursor="hand2",
            command=switch_to_login
        )

    else:

        tk.Label(
            switch_frame,
            text="Don't have an account?",
            font=("Segoe UI", 9),
            bg=CARD,
            fg=MUTED
        ).pack(
            side="left"
        )

        switch_button = tk.Button(
            switch_frame,
            text=" Create Account",
            font=("Segoe UI", 9, "bold"),
            bg=CARD,
            fg=ACCENT,
            activebackground=CARD,
            activeforeground=ACCENT_HOVER,
            relief="flat",
            bd=0,
            cursor="hand2",
            command=switch_to_register
        )

    switch_button.pack(
        side="left"
    )


# =========================================================
# LEFT BRANDING PANEL
# =========================================================

left_frame = tk.Frame(
    root,
    bg=BG,
    width=450,
    height=620
)

left_frame.pack(
    side="left",
    fill="both"
)

left_frame.pack_propagate(False)


# Logo circle

logo_frame = tk.Frame(
    left_frame,
    bg=BG
)

logo_frame.pack(
    pady=(105, 20)
)

logo = tk.Canvas(
    logo_frame,
    width=90,
    height=90,
    bg=BG,
    highlightthickness=0
)

logo.pack()

logo.create_oval(
    8,
    8,
    82,
    82,
    fill=ACCENT,
    outline=""
)

logo.create_text(
    45,
    45,
    text="⚡",
    font=("Segoe UI Symbol", 36),
    fill="#082F49"
)


# Brand title

brand_title = tk.Label(
    left_frame,
    text="Smart Home\nElectricity Monitor",
    font=("Segoe UI", 25, "bold"),
    bg=BG,
    fg=TEXT,
    justify="center"
)

brand_title.pack()


brand_subtitle = tk.Label(
    left_frame,
    text="Monitor • Analyze • Save Energy",
    font=("Segoe UI", 11),
    bg=BG,
    fg=MUTED
)

brand_subtitle.pack(
    pady=(12, 30)
)


# Features

features = [
    "⚡  Track appliance consumption",
    "📊  Analyze electricity usage",
    "💰  Estimate monthly electricity bill",
    "📄  Generate detailed reports"
]

for feature in features:

    label = tk.Label(
        left_frame,
        text=feature,
        font=("Segoe UI", 10),
        bg=BG,
        fg="#CBD5E1",
        anchor="w"
    )

    label.pack(
        anchor="w",
        padx=80,
        pady=5
    )


# =========================================================
# RIGHT FORM CARD
# =========================================================

right_frame = tk.Frame(
    root,
    bg=BG,
    width=550,
    height=620
)

right_frame.pack(
    side="right",
    fill="both"
)

right_frame.pack_propagate(False)


card = tk.Frame(
    right_frame,
    bg=CARD
)

card.place(
    relx=0.5,
    rely=0.5,
    anchor="center",
    width=420,
    height=500
)


# Small top accent

accent_line = tk.Frame(
    card,
    bg=ACCENT,
    height=4
)

accent_line.pack(
    fill="x"
)


form_frame = tk.Frame(
    card,
    bg=CARD
)

form_frame.pack(
    fill="both",
    expand=True,
    padx=42,
    pady=35
)


# =========================================================
# START LOGIN FORM
# =========================================================

build_form()


# =========================================================
# KEYBOARD SUPPORT
# =========================================================

root.bind(
    "<Return>",
    lambda event: login_user()
    if not register_mode
    else register_user()
)


# =========================================================
# START APP
# =========================================================

root.mainloop()