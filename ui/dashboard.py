import tkinter as tk
from tkinter import ttk
import sqlite3
import os
from datetime import datetime, timedelta

from calculations import calculate_slab_bill, get_consumption_status


# =========================================================
# DATABASE
# =========================================================

DB_PATH = os.path.join(
    "database",
    "electricity.db"
)


def connect_db():
    return sqlite3.connect(DB_PATH)


# =========================================================
# USER
# =========================================================

try:
    USER_ID = int(__import__("sys").argv[1])
except (IndexError, ValueError):
    USER_ID = 0


# =========================================================
# COLORS
# =========================================================

BG = "#0F172A"
CARD = "#1E293B"
CARD_HOVER = "#273449"

TEXT = "#F8FAFC"
MUTED = "#94A3B8"

ACCENT = "#38BDF8"
GREEN = "#22C55E"
ORANGE = "#F59E0B"
RED = "#EF4444"
PURPLE = "#A78BFA"

BORDER = "#334155"


# =========================================================
# WINDOW
# =========================================================

root = tk.Tk()

root.title("Electricity Analytics Dashboard")
root.geometry("1200x760")
root.configure(bg=BG)

root.minsize(1000, 650)


# =========================================================
# TREEVIEW STYLE
# =========================================================

style = ttk.Style()

try:
    style.theme_use("clam")
except:
    pass

style.configure(
    "Treeview",
    background=CARD,
    foreground=TEXT,
    fieldbackground=CARD,
    rowheight=34,
    borderwidth=0,
    font=("Segoe UI", 9)
)

style.configure(
    "Treeview.Heading",
    background="#273449",
    foreground=TEXT,
    font=("Segoe UI", 9, "bold"),
    relief="flat"
)

style.map(
    "Treeview",
    background=[
        ("selected", "#164E63")
    ],
    foreground=[
        ("selected", TEXT)
    ]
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
    padx=28,
    pady=(22, 12)
)


title_frame = tk.Frame(
    header,
    bg=BG
)

title_frame.pack(
    side="left"
)


tk.Label(
    title_frame,
    text="Electricity Analytics",
    font=("Segoe UI", 25, "bold"),
    bg=BG,
    fg=TEXT
).pack(
    anchor="w"
)


tk.Label(
    title_frame,
    text="Monitor and understand your home's electricity consumption",
    font=("Segoe UI", 10),
    bg=BG,
    fg=MUTED
).pack(
    anchor="w",
    pady=(4, 0)
)


refresh_button = tk.Button(
    header,
    text="↻  Refresh Analytics",
    font=("Segoe UI", 10, "bold"),
    bg=ACCENT,
    fg="#082F49",
    activebackground="#0EA5E9",
    activeforeground="white",
    relief="flat",
    bd=0,
    cursor="hand2",
    command=lambda: load_analytics()
)

refresh_button.pack(
    side="right",
    ipadx=14,
    ipady=9
)


# =========================================================
# SCROLLABLE MAIN AREA
# =========================================================

outer = tk.Frame(
    root,
    bg=BG
)

outer.pack(
    fill="both",
    expand=True,
    padx=28,
    pady=(0, 20)
)


canvas = tk.Canvas(
    outer,
    bg=BG,
    highlightthickness=0
)

scrollbar = ttk.Scrollbar(
    outer,
    orient="vertical",
    command=canvas.yview
)

content = tk.Frame(
    canvas,
    bg=BG
)


content.bind(
    "<Configure>",
    lambda e: canvas.configure(
        scrollregion=canvas.bbox("all")
    )
)

canvas.create_window(
    (0, 0),
    window=content,
    anchor="nw"
)

canvas.configure(
    yscrollcommand=scrollbar.set
)

canvas.pack(
    side="left",
    fill="both",
    expand=True
)

scrollbar.pack(
    side="right",
    fill="y"
)


# =========================================================
# SUMMARY CARDS
# =========================================================

summary_frame = tk.Frame(
    content,
    bg=BG
)

summary_frame.pack(
    fill="x",
    pady=(0, 18)
)


def create_summary_card(
    parent,
    title,
    value,
    icon,
    color,
    column
):

    card = tk.Frame(
        parent,
        bg=CARD,
        highlightbackground=BORDER,
        highlightthickness=1
    )

    card.grid(
        row=0,
        column=column,
        padx=6,
        sticky="nsew"
    )

    parent.grid_columnconfigure(
        column,
        weight=1
    )

    top = tk.Frame(
        card,
        bg=CARD
    )

    top.pack(
        fill="x",
        padx=18,
        pady=(16, 5)
    )

    tk.Label(
        top,
        text=icon,
        font=("Segoe UI Symbol", 20),
        bg=CARD,
        fg=color
    ).pack(
        side="left"
    )

    tk.Label(
        top,
        text=title,
        font=("Segoe UI", 9),
        bg=CARD,
        fg=MUTED
    ).pack(
        side="left",
        padx=10
    )

    value_label = tk.Label(
        card,
        text=value,
        font=("Segoe UI", 20, "bold"),
        bg=CARD,
        fg=TEXT
    )

    value_label.pack(
        anchor="w",
        padx=18,
        pady=(4, 16)
    )

    return value_label


total_value = create_summary_card(
    summary_frame,
    "TOTAL USAGE",
    "0.00 kWh",
    "⚡",
    ACCENT,
    0
)

month_value = create_summary_card(
    summary_frame,
    "THIS MONTH",
    "0.00 kWh",
    "📅",
    PURPLE,
    1
)

average_value = create_summary_card(
    summary_frame,
    "AVG DAILY",
    "0.00 kWh",
    "📊",
    GREEN,
    2
)

bill_value = create_summary_card(
    summary_frame,
    "ESTIMATED BILL",
    "₹0.00",
    "💰",
    ORANGE,
    3
)


# =========================================================
# STATUS + HIGHEST APPLIANCE
# =========================================================

info_frame = tk.Frame(
    content,
    bg=BG
)

info_frame.pack(
    fill="x",
    pady=(0, 18)
)


# Status card

status_card = tk.Frame(
    info_frame,
    bg=CARD,
    highlightbackground=BORDER,
    highlightthickness=1
)

status_card.pack(
    side="left",
    fill="both",
    expand=True,
    padx=(0, 7)
)


tk.Label(
    status_card,
    text="CONSUMPTION STATUS",
    font=("Segoe UI", 9, "bold"),
    bg=CARD,
    fg=MUTED
).pack(
    anchor="w",
    padx=20,
    pady=(16, 4)
)


status_value = tk.Label(
    status_card,
    text="NORMAL",
    font=("Segoe UI", 20, "bold"),
    bg=CARD,
    fg=GREEN
)

status_value.pack(
    anchor="w",
    padx=20,
    pady=(2, 16)
)


# Highest appliance card

highest_card = tk.Frame(
    info_frame,
    bg=CARD,
    highlightbackground=BORDER,
    highlightthickness=1
)

highest_card.pack(
    side="right",
    fill="both",
    expand=True,
    padx=(7, 0)
)


tk.Label(
    highest_card,
    text="HIGHEST CONSUMING APPLIANCE",
    font=("Segoe UI", 9, "bold"),
    bg=CARD,
    fg=MUTED
).pack(
    anchor="w",
    padx=20,
    pady=(16, 4)
)


highest_value = tk.Label(
    highest_card,
    text="No data",
    font=("Segoe UI", 17, "bold"),
    bg=CARD,
    fg=TEXT
)

highest_value.pack(
    anchor="w",
    padx=20,
    pady=(2, 16)
)


# =========================================================
# CHARTS
# =========================================================

charts_frame = tk.Frame(
    content,
    bg=BG
)

charts_frame.pack(
    fill="x",
    pady=(0, 18)
)


# ---------------- MONTHLY CHART ----------------

monthly_card = tk.Frame(
    charts_frame,
    bg=CARD,
    highlightbackground=BORDER,
    highlightthickness=1
)

monthly_card.pack(
    side="left",
    fill="both",
    expand=True,
    padx=(0, 7)
)


tk.Label(
    monthly_card,
    text="Monthly Consumption",
    font=("Segoe UI", 12, "bold"),
    bg=CARD,
    fg=TEXT
).pack(
    anchor="w",
    padx=18,
    pady=(15, 0)
)


tk.Label(
    monthly_card,
    text="Units consumed per month",
    font=("Segoe UI", 9),
    bg=CARD,
    fg=MUTED
).pack(
    anchor="w",
    padx=18
)


monthly_canvas = tk.Canvas(
    monthly_card,
    height=260,
    bg=CARD,
    highlightthickness=0
)

monthly_canvas.pack(
    fill="both",
    expand=True,
    padx=10,
    pady=10
)


# ---------------- WEEKLY CHART ----------------

weekly_card = tk.Frame(
    charts_frame,
    bg=CARD,
    highlightbackground=BORDER,
    highlightthickness=1
)

weekly_card.pack(
    side="right",
    fill="both",
    expand=True,
    padx=(7, 0)
)


tk.Label(
    weekly_card,
    text="Last 7 Days",
    font=("Segoe UI", 12, "bold"),
    bg=CARD,
    fg=TEXT
).pack(
    anchor="w",
    padx=18,
    pady=(15, 0)
)


tk.Label(
    weekly_card,
    text="Daily electricity consumption",
    font=("Segoe UI", 9),
    bg=CARD,
    fg=MUTED
).pack(
    anchor="w",
    padx=18
)


weekly_canvas = tk.Canvas(
    weekly_card,
    height=260,
    bg=CARD,
    highlightthickness=0
)

weekly_canvas.pack(
    fill="both",
    expand=True,
    padx=10,
    pady=10
)


# =========================================================
# APPLIANCE TABLE
# =========================================================

appliance_card = tk.Frame(
    content,
    bg=CARD,
    highlightbackground=BORDER,
    highlightthickness=1
)

appliance_card.pack(
    fill="x",
    pady=(0, 18)
)


tk.Label(
    appliance_card,
    text="Appliance-wise Consumption",
    font=("Segoe UI", 13, "bold"),
    bg=CARD,
    fg=TEXT
).pack(
    anchor="w",
    padx=18,
    pady=(16, 2)
)


tk.Label(
    appliance_card,
    text="See which appliances are using the most electricity",
    font=("Segoe UI", 9),
    bg=CARD,
    fg=MUTED
).pack(
    anchor="w",
    padx=18,
    pady=(0, 12)
)


table_frame = tk.Frame(
    appliance_card,
    bg=CARD
)

table_frame.pack(
    fill="x",
    padx=15,
    pady=(0, 18)
)


columns = (
    "Appliance",
    "Power",
    "Hours",
    "Quantity",
    "Daily",
    "Monthly"
)


tree = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings",
    height=7
)


widths = {
    "Appliance": 210,
    "Power": 100,
    "Hours": 90,
    "Quantity": 90,
    "Daily": 110,
    "Monthly": 120
}


for col in columns:

    tree.heading(
        col,
        text=col
    )

    tree.column(
        col,
        width=widths[col],
        anchor="center"
    )


tree.pack(
    side="left",
    fill="x",
    expand=True
)


tree_scroll = ttk.Scrollbar(
    table_frame,
    orient="vertical",
    command=tree.yview
)

tree.configure(
    yscrollcommand=tree_scroll.set
)

tree_scroll.pack(
    side="right",
    fill="y"
)


# =========================================================
# SMART ENERGY TIP
# =========================================================

tip_card = tk.Frame(
    content,
    bg="#102A43",
    highlightbackground="#164E63",
    highlightthickness=1
)

tip_card.pack(
    fill="x",
    pady=(0, 20)
)


tk.Label(
    tip_card,
    text="💡  Smart Energy Tip",
    font=("Segoe UI", 11, "bold"),
    bg="#102A43",
    fg=ACCENT
).pack(
    anchor="w",
    padx=18,
    pady=(14, 4)
)


tip_label = tk.Label(
    tip_card,
    text="",
    font=("Segoe UI", 9),
    bg="#102A43",
    fg="#CBD5E1",
    wraplength=1000,
    justify="left"
)

tip_label.pack(
    anchor="w",
    padx=18,
    pady=(0, 14)
)


# =========================================================
# DATABASE QUERIES
# =========================================================

def get_total_usage():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT COALESCE(SUM(units), 0)
        FROM usage_history
        WHERE user_id = ?
        """,
        (USER_ID,)
    )

    result = cursor.fetchone()[0]

    conn.close()

    return result


def get_month_usage():

    current_month = datetime.now().strftime(
        "%Y-%m"
    )

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT COALESCE(SUM(units), 0)
        FROM usage_history
        WHERE user_id = ?
        AND substr(date, 1, 7) = ?
        """,
        (
            USER_ID,
            current_month
        )
    )

    result = cursor.fetchone()[0]

    conn.close()

    return result


def get_daily_average():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            COALESCE(SUM(units), 0),
            COUNT(DISTINCT date)
        FROM usage_history
        WHERE user_id = ?
        """,
        (USER_ID,)
    )

    total, days = cursor.fetchone()

    conn.close()

    if days == 0:
        return 0

    return total / days


def get_appliance_usage():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            a.name,
            a.power_watt,
            a.hours_per_day,
            a.quantity,
            COALESCE(
                SUM(uh.units),
                0
            )
        FROM appliances a

        LEFT JOIN usage_history uh
        ON a.id = uh.appliance_id
        AND uh.user_id = ?

        WHERE a.user_id = ?

        GROUP BY
            a.id,
            a.name,
            a.power_watt,
            a.hours_per_day,
            a.quantity

        ORDER BY
            COALESCE(SUM(uh.units), 0)
            DESC
        """,
        (
            USER_ID,
            USER_ID
        )
    )

    rows = cursor.fetchall()

    conn.close()

    return rows


def get_monthly_data():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            substr(date, 1, 7) AS month,
            SUM(units)
        FROM usage_history
        WHERE user_id = ?
        GROUP BY month
        ORDER BY month
        """,
        (USER_ID,)
    )

    rows = cursor.fetchall()

    conn.close()

    return rows[-6:]


def get_last_7_days():

    today = datetime.now().date()

    start_date = today - timedelta(days=6)

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
            date,
            SUM(units)
        FROM usage_history
        WHERE user_id = ?
        AND date >= ?
        GROUP BY date
        ORDER BY date
        """,
        (
            USER_ID,
            start_date.strftime("%Y-%m-%d")
        )
    )

    rows = cursor.fetchall()

    conn.close()

    usage_dict = {
        row[0]: row[1]
        for row in rows
    }

    result = []

    for i in range(7):

        date = start_date + timedelta(days=i)

        date_string = date.strftime(
            "%Y-%m-%d"
        )

        short_date = date.strftime(
            "%d %b"
        )

        result.append(
            (
                short_date,
                usage_dict.get(
                    date_string,
                    0
                )
            )
        )

    return result


# =========================================================
# DRAW BAR CHART
# =========================================================

def draw_bar_chart(
    canvas_widget,
    data,
    value_suffix=""
):

    canvas_widget.delete("all")

    if not data:
        canvas_widget.create_text(
            250,
            120,
            text="No usage data available",
            fill=MUTED,
            font=("Segoe UI", 10)
        )
        return

    canvas_widget.update_idletasks()

    width = canvas_widget.winfo_width()

    if width < 200:
        width = 500

    height = 260

    max_value = max(
        [value for _, value in data],
        default=1
    )

    if max_value <= 0:
        max_value = 1

    left = 45
    right = width - 20
    bottom = height - 40
    top = 20

    chart_width = right - left

    bar_count = len(data)

    gap = 15

    bar_width = (
        chart_width
        - gap * (bar_count - 1)
    ) / bar_count

    # Grid lines

    for i in range(5):

        value = (
            max_value
            * i
            / 4
        )

        y = (
            bottom
            - (
                (bottom - top)
                * i
                / 4
            )
        )

        canvas_widget.create_line(
            left,
            y,
            right,
            y,
            fill=BORDER
        )

        canvas_widget.create_text(
            left - 8,
            y,
            text=f"{value:.1f}",
            fill=MUTED,
            font=("Segoe UI", 7),
            anchor="e"
        )

    for index, (label, value) in enumerate(data):

        x1 = (
            left
            + index
            * (
                bar_width
                + gap
            )
        )

        x2 = x1 + bar_width

        bar_height = (
            (value / max_value)
            * (bottom - top)
        )

        y1 = bottom - bar_height
        y2 = bottom

        if value > 0:

            canvas_widget.create_rectangle(
                x1,
                y1,
                x2,
                y2,
                fill=ACCENT,
                outline=""
            )

            canvas_widget.create_text(
                (x1 + x2) / 2,
                y1 - 8,
                text=f"{value:.1f}",
                fill=TEXT,
                font=("Segoe UI", 8, "bold")
            )

        canvas_widget.create_text(
            (x1 + x2) / 2,
            bottom + 18,
            text=label,
            fill=MUTED,
            font=("Segoe UI", 8)
        )


# =========================================================
# SMART TIP
# =========================================================

def generate_tip(
    total,
    monthly,
    average,
    status,
    appliances
):

    if not appliances:

        return (
            "Add your home appliances and save daily usage "
            "to start receiving electricity insights."
        )

    if status == "VERY HIGH":

        return (
            "Your electricity consumption is very high. "
            "Check high-power appliances such as AC, heater, "
            "geyser and refrigerator. Reduce unnecessary "
            "operating hours."
        )

    if status == "HIGH":

        return (
            "Your electricity usage is above the normal range. "
            "Try reducing appliance operating hours and switch "
            "off devices when they are not required."
        )

    if status == "NORMAL":

        return (
            "Your electricity consumption is in a normal range. "
            "Continue monitoring your daily usage to identify "
            "unnecessary power consumption."
        )

    return (
        "Great! Your electricity consumption is relatively low. "
        "Keep following energy-efficient habits."
    )


# =========================================================
# LOAD ANALYTICS
# =========================================================

def load_analytics():

    # -----------------------------------------
    # Clear table
    # -----------------------------------------

    for item in tree.get_children():

        tree.delete(item)

    # -----------------------------------------
    # Get data
    # -----------------------------------------

    total = get_total_usage()

    monthly = get_month_usage()

    average = get_daily_average()

    appliance_data = get_appliance_usage()

    monthly_data = get_monthly_data()

    weekly_data = get_last_7_days()

    # -----------------------------------------
    # Bill
    # -----------------------------------------

    bill = calculate_slab_bill(
        monthly
    )

    # -----------------------------------------
    # Status
    # -----------------------------------------

    status = get_consumption_status(
        monthly
    )

    # -----------------------------------------
    # Summary
    # -----------------------------------------

    total_value.config(
        text=f"{total:.2f} kWh"
    )

    month_value.config(
        text=f"{monthly:.2f} kWh"
    )

    average_value.config(
        text=f"{average:.2f} kWh"
    )

    bill_value.config(
        text=f"₹{bill:.2f}"
    )

    # -----------------------------------------
    # Status color
    # -----------------------------------------

    if status == "LOW":

        status_color = GREEN

    elif status == "NORMAL":

        status_color = GREEN

    elif status == "HIGH":

        status_color = ORANGE

    else:

        status_color = RED

    status_value.config(
        text=status,
        fg=status_color
    )

    # -----------------------------------------
    # Highest appliance
    # -----------------------------------------

    if appliance_data:

        highest = appliance_data[0]

        highest_value.config(
            text=(
                f"{highest[0]}  •  "
                f"{highest[4]:.2f} kWh"
            )
        )

    else:

        highest_value.config(
            text="No data"
        )

    # -----------------------------------------
    # Appliance table
    # -----------------------------------------

    for row in appliance_data:

        name = row[0]
        power = row[1]
        hours = row[2]
        quantity = row[3]
        total_usage = row[4]

        daily_usage = (
            power
            * hours
            * quantity
        ) / 1000

        monthly_usage = (
            daily_usage
            * 30
        )

        tree.insert(
            "",
            "end",
            values=(
                name,
                f"{power:.0f} W",
                f"{hours:.1f}",
                quantity,
                f"{daily_usage:.2f} kWh",
                f"{monthly_usage:.2f} kWh"
            )
        )

    # -----------------------------------------
    # Charts
    # -----------------------------------------

    draw_bar_chart(
        monthly_canvas,
        monthly_data
    )

    draw_bar_chart(
        weekly_canvas,
        weekly_data
    )

    # -----------------------------------------
    # Smart Tip
    # -----------------------------------------

    tip = generate_tip(
        total,
        monthly,
        average,
        status,
        appliance_data
    )

    tip_label.config(
        text=tip
    )


# =========================================================
# MOUSE WHEEL
# =========================================================

def mouse_wheel(event):

    canvas.yview_scroll(
        int(-1 * (event.delta / 120)),
        "units"
    )


canvas.bind_all(
    "<MouseWheel>",
    mouse_wheel
)


# =========================================================
# LOAD
# =========================================================

load_analytics()


# =========================================================
# START
# =========================================================

root.mainloop()