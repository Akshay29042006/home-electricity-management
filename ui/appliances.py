import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import sys

from database import connect_db
from calculations import calculate_daily_units, calculate_monthly_units


# =========================================================
# USER SESSION
# =========================================================

if len(sys.argv) < 2:
    messagebox.showerror(
        "Access Error",
        "User session not found.\nPlease login first."
    )
    sys.exit()

USER_ID = int(sys.argv[1])


# =========================================================
# THEME
# =========================================================

BG = "#0F172A"
SIDEBAR = "#111827"
CARD = "#1E293B"
CARD_HOVER = "#273449"

TEXT = "#F8FAFC"
MUTED = "#94A3B8"

ACCENT = "#38BDF8"
GREEN = "#22C55E"
ORANGE = "#F59E0B"
RED = "#EF4444"

BORDER = "#334155"


# =========================================================
# DATABASE FUNCTIONS
# =========================================================

def get_appliances():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            id,
            name,
            power_watt,
            hours_per_day,
            quantity
        FROM appliances
        WHERE user_id = ?
        ORDER BY id DESC
    """, (USER_ID,))

    rows = cursor.fetchall()

    conn.close()

    return rows


def refresh_table():

    for item in appliance_tree.get_children():
        appliance_tree.delete(item)

    appliances = get_appliances()

    total_appliances = len(appliances)

    count_label.config(
        text=f"{total_appliances} Appliances"
    )

    for appliance in appliances:

        appliance_id = appliance[0]
        name = appliance[1]
        power = float(appliance[2])
        hours = float(appliance[3])
        quantity = int(appliance[4])

        daily_units = calculate_daily_units(
            power,
            hours,
            quantity
        )

        monthly_units = calculate_monthly_units(
            power,
            hours,
            quantity
        )

        appliance_tree.insert(
            "",
            tk.END,
            values=(
                appliance_id,
                name,
                f"{power:.0f} W",
                f"{hours:.1f} h",
                quantity,
                f"{daily_units:.2f} kWh",
                f"{monthly_units:.2f} kWh"
            )
        )


# =========================================================
# CLEAR FORM
# =========================================================

def clear_form():

    name_entry.delete(
        0,
        tk.END
    )

    power_entry.delete(
        0,
        tk.END
    )

    hours_entry.delete(
        0,
        tk.END
    )

    quantity_entry.delete(
        0,
        tk.END
    )

    quantity_entry.insert(
        0,
        "1"
    )

    appliance_tree.selection_remove(
        appliance_tree.selection()
    )

    name_entry.focus()


# =========================================================
# ADD APPLIANCE
# =========================================================

def add_appliance():

    name = name_entry.get().strip()
    power = power_entry.get().strip()
    hours = hours_entry.get().strip()
    quantity = quantity_entry.get().strip()

    if not name or not power or not hours or not quantity:

        messagebox.showwarning(
            "Missing Information",
            "Please fill all fields."
        )

        return

    try:

        power = float(power)
        hours = float(hours)
        quantity = int(quantity)

    except ValueError:

        messagebox.showerror(
            "Invalid Input",
            "Power and Hours must be numbers.\n"
            "Quantity must be a whole number."
        )

        return

    if power <= 0:

        messagebox.showerror(
            "Invalid Power",
            "Power must be greater than 0."
        )

        return

    if hours <= 0 or hours > 24:

        messagebox.showerror(
            "Invalid Hours",
            "Daily usage hours must be between 0 and 24."
        )

        return

    if quantity <= 0:

        messagebox.showerror(
            "Invalid Quantity",
            "Quantity must be at least 1."
        )

        return

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO appliances
        (
            user_id,
            name,
            power_watt,
            hours_per_day,
            quantity
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        USER_ID,
        name,
        power,
        hours,
        quantity
    ))

    conn.commit()
    conn.close()

    messagebox.showinfo(
        "Success",
        f"{name} added successfully."
    )

    clear_form()
    refresh_table()


# =========================================================
# GET SELECTED APPLIANCE
# =========================================================

def get_selected_appliance():

    selected = appliance_tree.selection()

    if not selected:

        messagebox.showwarning(
            "No Selection",
            "Please select an appliance first."
        )

        return None

    values = appliance_tree.item(
        selected[0],
        "values"
    )

    return values


# =========================================================
# LOAD SELECTED
# =========================================================

def load_selected():

    values = get_selected_appliance()

    if not values:
        return

    name_entry.delete(
        0,
        tk.END
    )

    name_entry.insert(
        0,
        values[1]
    )

    power_entry.delete(
        0,
        tk.END
    )

    power_entry.insert(
        0,
        values[2].replace(
            " W",
            ""
        )
    )

    hours_entry.delete(
        0,
        tk.END
    )

    hours_entry.insert(
        0,
        values[3].replace(
            " h",
            ""
        )
    )

    quantity_entry.delete(
        0,
        tk.END
    )

    quantity_entry.insert(
        0,
        values[4]
    )


# =========================================================
# UPDATE APPLIANCE
# =========================================================

def update_appliance():

    values = get_selected_appliance()

    if not values:
        return

    appliance_id = values[0]

    name = name_entry.get().strip()
    power = power_entry.get().strip()
    hours = hours_entry.get().strip()
    quantity = quantity_entry.get().strip()

    if not name or not power or not hours or not quantity:

        messagebox.showwarning(
            "Missing Information",
            "Please fill all fields."
        )

        return

    try:

        power = float(power)
        hours = float(hours)
        quantity = int(quantity)

    except ValueError:

        messagebox.showerror(
            "Invalid Input",
            "Please enter valid values."
        )

        return

    if power <= 0:

        messagebox.showerror(
            "Invalid Power",
            "Power must be greater than 0."
        )

        return

    if hours <= 0 or hours > 24:

        messagebox.showerror(
            "Invalid Hours",
            "Hours must be between 0 and 24."
        )

        return

    if quantity <= 0:

        messagebox.showerror(
            "Invalid Quantity",
            "Quantity must be at least 1."
        )

        return

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE appliances
        SET
            name = ?,
            power_watt = ?,
            hours_per_day = ?,
            quantity = ?
        WHERE
            id = ?
            AND user_id = ?
    """, (
        name,
        power,
        hours,
        quantity,
        appliance_id,
        USER_ID
    ))

    conn.commit()

    updated = cursor.rowcount

    conn.close()

    if updated == 0:

        messagebox.showerror(
            "Update Failed",
            "Appliance could not be updated."
        )

        return

    messagebox.showinfo(
        "Updated",
        f"{name} updated successfully."
    )

    clear_form()
    refresh_table()


# =========================================================
# DELETE APPLIANCE
# =========================================================

def delete_appliance():

    values = get_selected_appliance()

    if not values:
        return

    appliance_id = values[0]
    appliance_name = values[1]

    confirm = messagebox.askyesno(
        "Delete Appliance",
        f"Are you sure you want to delete\n"
        f"'{appliance_name}'?"
    )

    if not confirm:
        return

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM appliances
        WHERE
            id = ?
            AND user_id = ?
    """, (
        appliance_id,
        USER_ID
    ))

    conn.commit()

    deleted = cursor.rowcount

    conn.close()

    if deleted == 0:

        messagebox.showerror(
            "Delete Failed",
            "Appliance could not be deleted."
        )

        return

    messagebox.showinfo(
        "Deleted",
        f"{appliance_name} deleted successfully."
    )

    clear_form()
    refresh_table()


# =========================================================
# MAIN WINDOW
# =========================================================

root = tk.Tk()

root.title(
    "Smart Home Electricity Monitor - Appliances"
)

root.geometry(
    "1200x760"
)

root.minsize(
    1050,
    650
)

root.configure(
    bg=BG
)


# =========================================================
# HEADER
# =========================================================

header = tk.Frame(
    root,
    bg=BG
)

header.pack(
    fill="x",
    padx=35,
    pady=(30, 15)
)


header_left = tk.Frame(
    header,
    bg=BG
)

header_left.pack(
    side="left"
)


tk.Label(
    header_left,
    text="🏠  My Appliances",
    bg=BG,
    fg=TEXT,
    font=("Arial", 26, "bold")
).pack(
    anchor="w"
)


tk.Label(
    header_left,
    text="Manage your home's electrical appliances",
    bg=BG,
    fg=MUTED,
    font=("Arial", 11)
).pack(
    anchor="w",
    pady=5
)


count_label = tk.Label(
    header,
    text="0 Appliances",
    bg=CARD,
    fg=ACCENT,
    font=("Arial", 11, "bold"),
    padx=18,
    pady=10
)

count_label.pack(
    side="right"
)


# =========================================================
# FORM CARD
# =========================================================

form_card = tk.Frame(
    root,
    bg=CARD,
    highlightbackground=BORDER,
    highlightthickness=1
)

form_card.pack(
    fill="x",
    padx=35,
    pady=10
)


tk.Label(
    form_card,
    text="Add / Edit Appliance",
    bg=CARD,
    fg=TEXT,
    font=("Arial", 15, "bold")
).grid(
    row=0,
    column=0,
    columnspan=8,
    sticky="w",
    padx=20,
    pady=(18, 12)
)


# ---------------------------------------------------------
# Name
# ---------------------------------------------------------

tk.Label(
    form_card,
    text="Appliance Name",
    bg=CARD,
    fg=MUTED,
    font=("Arial", 9, "bold")
).grid(
    row=1,
    column=0,
    padx=(20, 5),
    pady=5,
    sticky="w"
)


name_entry = tk.Entry(
    form_card,
    bg="#0F172A",
    fg=TEXT,
    insertbackground=TEXT,
    relief="flat",
    font=("Arial", 11)
)

name_entry.grid(
    row=2,
    column=0,
    padx=(20, 8),
    pady=(0, 20),
    ipady=7
)


# ---------------------------------------------------------
# Power
# ---------------------------------------------------------

tk.Label(
    form_card,
    text="Power (Watts)",
    bg=CARD,
    fg=MUTED,
    font=("Arial", 9, "bold")
).grid(
    row=1,
    column=1,
    padx=5,
    pady=5,
    sticky="w"
)


power_entry = tk.Entry(
    form_card,
    bg="#0F172A",
    fg=TEXT,
    insertbackground=TEXT,
    relief="flat",
    font=("Arial", 11),
    width=15
)

power_entry.grid(
    row=2,
    column=1,
    padx=8,
    pady=(0, 20),
    ipady=7
)


# ---------------------------------------------------------
# Hours
# ---------------------------------------------------------

tk.Label(
    form_card,
    text="Hours / Day",
    bg=CARD,
    fg=MUTED,
    font=("Arial", 9, "bold")
).grid(
    row=1,
    column=2,
    padx=5,
    pady=5,
    sticky="w"
)


hours_entry = tk.Entry(
    form_card,
    bg="#0F172A",
    fg=TEXT,
    insertbackground=TEXT,
    relief="flat",
    font=("Arial", 11),
    width=15
)

hours_entry.grid(
    row=2,
    column=2,
    padx=8,
    pady=(0, 20),
    ipady=7
)


# ---------------------------------------------------------
# Quantity
# ---------------------------------------------------------

tk.Label(
    form_card,
    text="Quantity",
    bg=CARD,
    fg=MUTED,
    font=("Arial", 9, "bold")
).grid(
    row=1,
    column=3,
    padx=5,
    pady=5,
    sticky="w"
)


quantity_entry = tk.Entry(
    form_card,
    bg="#0F172A",
    fg=TEXT,
    insertbackground=TEXT,
    relief="flat",
    font=("Arial", 11),
    width=10
)

quantity_entry.grid(
    row=2,
    column=3,
    padx=8,
    pady=(0, 20),
    ipady=7
)

quantity_entry.insert(
    0,
    "1"
)


# =========================================================
# BUTTONS
# =========================================================

button_frame = tk.Frame(
    form_card,
    bg=CARD
)

button_frame.grid(
    row=2,
    column=4,
    columnspan=4,
    padx=15,
    pady=(0, 20)
)


add_button = tk.Button(
    button_frame,
    text="＋ Add",
    command=add_appliance,
    bg=GREEN,
    fg="white",
    activebackground=GREEN,
    activeforeground="white",
    relief="flat",
    bd=0,
    font=("Arial", 10, "bold"),
    width=12,
    cursor="hand2"
)

add_button.grid(
    row=0,
    column=0,
    padx=4,
    ipady=6
)


update_button = tk.Button(
    button_frame,
    text="✎ Update",
    command=update_appliance,
    bg=ACCENT,
    fg="#082F49",
    activebackground=ACCENT,
    activeforeground="#082F49",
    relief="flat",
    bd=0,
    font=("Arial", 10, "bold"),
    width=12,
    cursor="hand2"
)

update_button.grid(
    row=0,
    column=1,
    padx=4,
    ipady=6
)


delete_button = tk.Button(
    button_frame,
    text="✕ Delete",
    command=delete_appliance,
    bg=RED,
    fg="white",
    activebackground=RED,
    activeforeground="white",
    relief="flat",
    bd=0,
    font=("Arial", 10, "bold"),
    width=12,
    cursor="hand2"
)

delete_button.grid(
    row=0,
    column=2,
    padx=4,
    ipady=6
)


clear_button = tk.Button(
    button_frame,
    text="↻ Clear",
    command=clear_form,
    bg="#475569",
    fg=TEXT,
    activebackground="#64748B",
    activeforeground=TEXT,
    relief="flat",
    bd=0,
    font=("Arial", 10, "bold"),
    width=12,
    cursor="hand2"
)

clear_button.grid(
    row=0,
    column=3,
    padx=4,
    ipady=6
)


# =========================================================
# TABLE SECTION
# =========================================================

table_card = tk.Frame(
    root,
    bg=CARD,
    highlightbackground=BORDER,
    highlightthickness=1
)

table_card.pack(
    fill="both",
    expand=True,
    padx=35,
    pady=15
)


# ---------------------------------------------------------
# Table Header
# ---------------------------------------------------------

table_header = tk.Frame(
    table_card,
    bg=CARD
)

table_header.pack(
    fill="x",
    padx=20,
    pady=15
)


tk.Label(
    table_header,
    text="Your Appliances",
    bg=CARD,
    fg=TEXT,
    font=("Arial", 15, "bold")
).pack(
    side="left"
)


tk.Label(
    table_header,
    text="Double-click a row to edit",
    bg=CARD,
    fg=MUTED,
    font=("Arial", 9)
).pack(
    side="right"
)


# =========================================================
# TREEVIEW STYLE
# =========================================================

style = ttk.Style()

try:
    style.theme_use(
        "clam"
    )
except tk.TclError:
    pass


style.configure(
    "Treeview",
    background="#0F172A",
    foreground=TEXT,
    fieldbackground="#0F172A",
    rowheight=38,
    borderwidth=0,
    font=("Arial", 10)
)

style.configure(
    "Treeview.Heading",
    background="#334155",
    foreground=TEXT,
    font=("Arial", 10, "bold"),
    relief="flat"
)

style.map(
    "Treeview",
    background=[
        ("selected", "#075985")
    ],
    foreground=[
        ("selected", "white")
    ]
)


# =========================================================
# TABLE
# =========================================================

table_container = tk.Frame(
    table_card,
    bg=CARD
)

table_container.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=(0, 20)
)


columns = (
    "ID",
    "Appliance",
    "Power",
    "Hours",
    "Quantity",
    "Daily Usage",
    "Monthly Usage"
)


appliance_tree = ttk.Treeview(
    table_container,
    columns=columns,
    show="headings",
    selectmode="browse"
)


# Headings

for column in columns:

    appliance_tree.heading(
        column,
        text=column
    )


# Column widths

appliance_tree.column(
    "ID",
    width=50,
    anchor="center"
)

appliance_tree.column(
    "Appliance",
    width=190,
    anchor="w"
)

appliance_tree.column(
    "Power",
    width=110,
    anchor="center"
)

appliance_tree.column(
    "Hours",
    width=100,
    anchor="center"
)

appliance_tree.column(
    "Quantity",
    width=90,
    anchor="center"
)

appliance_tree.column(
    "Daily Usage",
    width=150,
    anchor="center"
)

appliance_tree.column(
    "Monthly Usage",
    width=170,
    anchor="center"
)


appliance_tree.pack(
    side="left",
    fill="both",
    expand=True
)


# =========================================================
# SCROLLBAR
# =========================================================

scrollbar = ttk.Scrollbar(
    table_container,
    orient="vertical",
    command=appliance_tree.yview
)

scrollbar.pack(
    side="right",
    fill="y"
)

appliance_tree.configure(
    yscrollcommand=scrollbar.set
)


# =========================================================
# DOUBLE CLICK
# =========================================================

appliance_tree.bind(
    "<Double-1>",
    lambda event: load_selected()
)


# =========================================================
# FOOTER
# =========================================================

footer = tk.Label(
    root,
    text="⚡ Smart Home Electricity Monitor  •  Appliance Management",
    bg=BG,
    fg="#64748B",
    font=("Arial", 8)
)

footer.pack(
    pady=10
)


# =========================================================
# INITIAL LOAD
# =========================================================

refresh_table()

name_entry.focus()


# =========================================================
# START
# =========================================================

root.mainloop()