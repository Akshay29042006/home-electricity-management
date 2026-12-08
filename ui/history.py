import tkinter as tk
from tkinter import ttk, messagebox
import sys
from datetime import date

from database import connect_db
from calculations import calculate_daily_units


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
CARD = "#1E293B"
CARD_HOVER = "#273449"

TEXT = "#F8FAFC"
MUTED = "#94A3B8"

ACCENT = "#38BDF8"
GREEN = "#22C55E"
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
        ORDER BY name
    """, (USER_ID,))

    rows = cursor.fetchall()

    conn.close()

    return rows


def get_history():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            usage_history.id,
            usage_history.date,
            COALESCE(
                appliances.name,
                'Deleted Appliance'
            ),
            usage_history.units
        FROM usage_history
        LEFT JOIN appliances
            ON usage_history.appliance_id =
               appliances.id
        WHERE usage_history.user_id = ?
        ORDER BY usage_history.date DESC,
                 usage_history.id DESC
    """, (USER_ID,))

    rows = cursor.fetchall()

    conn.close()

    return rows


def get_total_usage():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COALESCE(SUM(units), 0)
        FROM usage_history
        WHERE user_id = ?
    """, (USER_ID,))

    total = cursor.fetchone()[0]

    conn.close()

    return float(total)


def get_recorded_days():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(DISTINCT date)
        FROM usage_history
        WHERE user_id = ?
    """, (USER_ID,))

    days = cursor.fetchone()[0]

    conn.close()

    return int(days)


# =========================================================
# REFRESH HISTORY TABLE
# =========================================================

def refresh_history():

    for item in history_tree.get_children():
        history_tree.delete(item)

    rows = get_history()

    for row in rows:

        history_id = row[0]
        history_date = row[1]
        appliance = row[2]
        units = float(row[3])

        history_tree.insert(
            "",
            tk.END,
            values=(
                history_id,
                history_date,
                appliance,
                f"{units:.2f} kWh"
            )
        )

    total = get_total_usage()
    days = get_recorded_days()

    total_usage_label.config(
        text=f"{total:.2f} kWh"
    )

    recorded_days_label.config(
        text=str(days)
    )

    record_count_label.config(
        text=f"{len(rows)} Records"
    )


# =========================================================
# SAVE TODAY'S USAGE
# =========================================================

def save_today_usage():

    appliances = get_appliances()

    if not appliances:

        messagebox.showwarning(
            "No Appliances",
            "Please add at least one appliance first."
        )

        return

    today = date.today().isoformat()

    conn = connect_db()
    cursor = conn.cursor()

    # -----------------------------------------------------
    # Duplicate check
    # -----------------------------------------------------

    cursor.execute("""
        SELECT COUNT(*)
        FROM usage_history
        WHERE user_id = ?
        AND date = ?
    """, (
        USER_ID,
        today
    ))

    already_saved = cursor.fetchone()[0]

    if already_saved > 0:

        conn.close()

        messagebox.showwarning(
            "Already Saved",
            "Today's usage has already been recorded."
        )

        return

    # -----------------------------------------------------
    # Save usage for every appliance
    # -----------------------------------------------------

    total_today = 0

    for appliance in appliances:

        appliance_id = appliance[0]
        power = float(appliance[2])
        hours = float(appliance[3])
        quantity = int(appliance[4])

        units = calculate_daily_units(
            power,
            hours,
            quantity
        )

        total_today += units

        cursor.execute("""
            INSERT INTO usage_history
            (
                user_id,
                appliance_id,
                date,
                units
            )
            VALUES (?, ?, ?, ?)
        """, (
            USER_ID,
            appliance_id,
            today,
            units
        ))

    conn.commit()
    conn.close()

    messagebox.showinfo(
        "Usage Saved",
        f"Today's electricity usage has been saved.\n\n"
        f"Date: {today}\n"
        f"Total Usage: {total_today:.2f} kWh"
    )

    refresh_history()


# =========================================================
# DELETE SELECTED RECORD
# =========================================================

def delete_selected():

    selected = history_tree.selection()

    if not selected:

        messagebox.showwarning(
            "No Selection",
            "Please select a history record first."
        )

        return

    values = history_tree.item(
        selected[0],
        "values"
    )

    history_id = values[0]
    history_date = values[1]
    appliance = values[2]

    confirm = messagebox.askyesno(
        "Delete Record",
        f"Delete this usage record?\n\n"
        f"Date: {history_date}\n"
        f"Appliance: {appliance}"
    )

    if not confirm:
        return

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM usage_history
        WHERE id = ?
        AND user_id = ?
    """, (
        history_id,
        USER_ID
    ))

    conn.commit()

    deleted = cursor.rowcount

    conn.close()

    if deleted == 0:

        messagebox.showerror(
            "Delete Failed",
            "The selected record could not be deleted."
        )

        return

    messagebox.showinfo(
        "Deleted",
        "Usage record deleted successfully."
    )

    refresh_history()


# =========================================================
# CLEAR SELECTION
# =========================================================

def clear_selection():

    history_tree.selection_remove(
        history_tree.selection()
    )


# =========================================================
# MAIN WINDOW
# =========================================================

root = tk.Tk()

root.title(
    "Smart Home Electricity Monitor - Usage History"
)

root.geometry(
    "1100x720"
)

root.minsize(
    950,
    620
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
    text="◷  Usage History",
    bg=BG,
    fg=TEXT,
    font=("Arial", 26, "bold")
).pack(
    anchor="w"
)


tk.Label(
    header_left,
    text="Track and review your electricity consumption",
    bg=BG,
    fg=MUTED,
    font=("Arial", 11)
).pack(
    anchor="w",
    pady=5
)


record_count_label = tk.Label(
    header,
    text="0 Records",
    bg=CARD,
    fg=ACCENT,
    font=("Arial", 11, "bold"),
    padx=18,
    pady=10
)

record_count_label.pack(
    side="right"
)


# =========================================================
# SUMMARY CARDS
# =========================================================

summary_frame = tk.Frame(
    root,
    bg=BG
)

summary_frame.pack(
    fill="x",
    padx=30,
    pady=10
)


def create_summary_card(
    parent,
    icon,
    title,
    value,
    accent
):

    card = tk.Frame(
        parent,
        bg=CARD,
        highlightbackground=BORDER,
        highlightthickness=1
    )

    card.pack(
        side="left",
        fill="both",
        expand=True,
        padx=6
    )

    top = tk.Frame(
        card,
        bg=CARD
    )

    top.pack(
        fill="x",
        padx=15,
        pady=(14, 3)
    )

    tk.Label(
        top,
        text=icon,
        bg=CARD,
        fg=accent,
        font=("Arial", 19)
    ).pack(
        side="left"
    )

    tk.Label(
        top,
        text=title,
        bg=CARD,
        fg=MUTED,
        font=("Arial", 9, "bold")
    ).pack(
        side="left",
        padx=8
    )

    value_label = tk.Label(
        card,
        text=value,
        bg=CARD,
        fg=TEXT,
        font=("Arial", 20, "bold")
    )

    value_label.pack(
        anchor="w",
        padx=18,
        pady=(2, 15)
    )

    return value_label


total_usage_label = create_summary_card(
    summary_frame,
    "⚡",
    "TOTAL USAGE",
    "0.00 kWh",
    ACCENT
)


recorded_days_label = create_summary_card(
    summary_frame,
    "📅",
    "RECORDED DAYS",
    "0",
    "#A78BFA"
)


create_summary_card(
    summary_frame,
    "✓",
    "TRACKING",
    "ACTIVE",
    GREEN
)


# =========================================================
# ACTION BAR
# =========================================================

action_frame = tk.Frame(
    root,
    bg=BG
)

action_frame.pack(
    fill="x",
    padx=35,
    pady=(20, 10)
)


tk.Label(
    action_frame,
    text="Usage Records",
    bg=BG,
    fg=TEXT,
    font=("Arial", 15, "bold")
).pack(
    side="left"
)


buttons_frame = tk.Frame(
    action_frame,
    bg=BG
)

buttons_frame.pack(
    side="right"
)


save_button = tk.Button(
    buttons_frame,
    text="＋ Save Today's Usage",
    command=save_today_usage,
    bg=GREEN,
    fg="white",
    activebackground=GREEN,
    activeforeground="white",
    relief="flat",
    bd=0,
    font=("Arial", 10, "bold"),
    cursor="hand2",
    padx=15,
    pady=8
)

save_button.pack(
    side="left",
    padx=4
)


refresh_button = tk.Button(
    buttons_frame,
    text="↻ Refresh",
    command=refresh_history,
    bg=ACCENT,
    fg="#082F49",
    activebackground=ACCENT,
    activeforeground="#082F49",
    relief="flat",
    bd=0,
    font=("Arial", 10, "bold"),
    cursor="hand2",
    padx=15,
    pady=8
)

refresh_button.pack(
    side="left",
    padx=4
)


delete_button = tk.Button(
    buttons_frame,
    text="✕ Delete",
    command=delete_selected,
    bg=RED,
    fg="white",
    activebackground=RED,
    activeforeground="white",
    relief="flat",
    bd=0,
    font=("Arial", 10, "bold"),
    cursor="hand2",
    padx=15,
    pady=8
)

delete_button.pack(
    side="left",
    padx=4
)


clear_button = tk.Button(
    buttons_frame,
    text="Clear Selection",
    command=clear_selection,
    bg="#475569",
    fg=TEXT,
    activebackground="#64748B",
    activeforeground=TEXT,
    relief="flat",
    bd=0,
    font=("Arial", 10, "bold"),
    cursor="hand2",
    padx=15,
    pady=8
)

clear_button.pack(
    side="left",
    padx=4
)


# =========================================================
# TABLE CARD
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
    pady=10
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
    pady=20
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
    "History.Treeview",
    background="#0F172A",
    foreground=TEXT,
    fieldbackground="#0F172A",
    rowheight=42,
    borderwidth=0,
    font=("Arial", 10)
)

style.configure(
    "History.Treeview.Heading",
    background="#334155",
    foreground=TEXT,
    font=("Arial", 10, "bold"),
    relief="flat"
)

style.map(
    "History.Treeview",
    background=[
        ("selected", "#075985")
    ],
    foreground=[
        ("selected", "white")
    ]
)


# =========================================================
# HISTORY TREE
# =========================================================

columns = (
    "ID",
    "Date",
    "Appliance",
    "Units"
)


history_tree = ttk.Treeview(
    table_container,
    columns=columns,
    show="headings",
    selectmode="browse",
    style="History.Treeview"
)


history_tree.heading(
    "ID",
    text="ID"
)

history_tree.heading(
    "Date",
    text="Date"
)

history_tree.heading(
    "Appliance",
    text="Appliance"
)

history_tree.heading(
    "Units",
    text="Energy Consumed"
)


history_tree.column(
    "ID",
    width=70,
    anchor="center"
)

history_tree.column(
    "Date",
    width=180,
    anchor="center"
)

history_tree.column(
    "Appliance",
    width=350,
    anchor="w"
)

history_tree.column(
    "Units",
    width=220,
    anchor="center"
)


history_tree.pack(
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
    command=history_tree.yview
)

scrollbar.pack(
    side="right",
    fill="y"
)

history_tree.configure(
    yscrollcommand=scrollbar.set
)


# =========================================================
# FOOTER
# =========================================================

footer = tk.Label(
    root,
    text=(
        "⚡ Smart Home Electricity Monitor  •  "
        "Usage data is linked to your account"
    ),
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

refresh_history()


# =========================================================
# START
# =========================================================

root.mainloop()