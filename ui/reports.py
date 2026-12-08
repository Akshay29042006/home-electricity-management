import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv
import sys
from datetime import datetime

from database import connect_db
from calculations import calculate_slab_bill, get_consumption_status
from config import HIGH_USAGE_LIMIT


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
INPUT_BG = "#0B1220"

TEXT = "#F8FAFC"
MUTED = "#94A3B8"

ACCENT = "#38BDF8"
GREEN = "#22C55E"
ORANGE = "#F59E0B"
RED = "#EF4444"
PURPLE = "#A78BFA"

BORDER = "#334155"


# =========================================================
# DATABASE
# =========================================================

def get_total_usage():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COALESCE(SUM(units), 0)
        FROM usage_history
        WHERE user_id = ?
    """, (USER_ID,))

    result = cursor.fetchone()[0]

    conn.close()

    return float(result)


def get_monthly_usage():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            substr(date, 1, 7) AS month,
            SUM(units)
        FROM usage_history
        WHERE user_id = ?
        GROUP BY substr(date, 1, 7)
        ORDER BY month DESC
    """, (USER_ID,))

    rows = cursor.fetchall()

    conn.close()

    return rows


def get_appliance_usage():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            COALESCE(
                appliances.name,
                'Deleted Appliance'
            ),
            SUM(usage_history.units)
        FROM usage_history
        LEFT JOIN appliances
            ON usage_history.appliance_id =
               appliances.id
        WHERE usage_history.user_id = ?
        GROUP BY usage_history.appliance_id
        ORDER BY SUM(usage_history.units) DESC
    """, (USER_ID,))

    rows = cursor.fetchall()

    conn.close()

    return rows


# =========================================================
# REFRESH REPORT
# =========================================================

def generate_report():

    # Clear monthly table
    for item in monthly_tree.get_children():
        monthly_tree.delete(item)

    # Clear appliance table
    for item in appliance_tree.get_children():
        appliance_tree.delete(item)

    total_units = get_total_usage()

    total_usage_card.config(
        text=f"{total_units:.2f} kWh"
    )

    total_bill = calculate_slab_bill(
        total_units
    )

    bill_card.config(
        text=f"₹{total_bill:.2f}"
    )

    status = get_consumption_status(
        total_units
    )

    status_card.config(
        text=status
    )

    # Status indicator

    if status == "LOW":

        status_card.config(
            fg=GREEN
        )

    elif status == "NORMAL":

        status_card.config(
            fg=ACCENT
        )

    elif status == "HIGH":

        status_card.config(
            fg=ORANGE
        )

    else:

        status_card.config(
            fg=RED
        )

    # Alert

    if total_units >= HIGH_USAGE_LIMIT:

        alert_label.config(
            text="⚠  High electricity consumption detected!",
            fg=RED
        )

    else:

        alert_label.config(
            text="✓  Your electricity consumption is under control.",
            fg=GREEN
        )

    # -----------------------------------------------------
    # Monthly
    # -----------------------------------------------------

    monthly_data = get_monthly_usage()

    for month, units in monthly_data:

        units = float(units)

        bill = calculate_slab_bill(
            units
        )

        monthly_status = get_consumption_status(
            units
        )

        monthly_tree.insert(
            "",
            tk.END,
            values=(
                month,
                f"{units:.2f} kWh",
                f"₹{bill:.2f}",
                monthly_status
            )
        )

    # -----------------------------------------------------
    # Appliance
    # -----------------------------------------------------

    appliance_data = get_appliance_usage()

    for appliance, units in appliance_data:

        appliance_tree.insert(
            "",
            tk.END,
            values=(
                appliance,
                f"{float(units):.2f} kWh"
            )
        )

    record_count_label.config(
        text=(
            f"{len(monthly_data)} Months  •  "
            f"{len(appliance_data)} Appliances"
        )
    )


# =========================================================
# CSV EXPORT
# =========================================================

def export_csv():

    monthly_data = get_monthly_usage()
    appliance_data = get_appliance_usage()
    total_units = get_total_usage()

    if not monthly_data and not appliance_data:

        messagebox.showwarning(
            "No Data",
            "There is no usage data available to export."
        )

        return

    file_path = filedialog.asksaveasfilename(
        title="Export Electricity Report",
        defaultextension=".csv",
        filetypes=[
            ("CSV Files", "*.csv"),
            ("All Files", "*.*")
        ],
        initialfile="electricity_report.csv"
    )

    if not file_path:
        return

    try:

        total_bill = calculate_slab_bill(
            total_units
        )

        status = get_consumption_status(
            total_units
        )

        with open(
            file_path,
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            writer = csv.writer(file)

            writer.writerow([
                "SMART HOME ELECTRICITY MONITOR"
            ])

            writer.writerow([
                "Electricity Usage Report"
            ])

            writer.writerow([])

            writer.writerow([
                "Generated On",
                datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
            ])

            writer.writerow([
                "User ID",
                USER_ID
            ])

            writer.writerow([])

            writer.writerow([
                "SUMMARY"
            ])

            writer.writerow([
                "Total Usage (kWh)",
                f"{total_units:.2f}"
            ])

            writer.writerow([
                "Estimated Bill",
                f"Rs. {total_bill:.2f}"
            ])

            writer.writerow([
                "Consumption Status",
                status
            ])

            writer.writerow([])

            writer.writerow([
                "MONTHLY USAGE"
            ])

            writer.writerow([
                "Month",
                "Units (kWh)",
                "Estimated Bill",
                "Status"
            ])

            for month, units in monthly_data:

                units = float(units)

                writer.writerow([
                    month,
                    f"{units:.2f}",
                    f"Rs. "
                    f"{calculate_slab_bill(units):.2f}",
                    get_consumption_status(units)
                ])

            writer.writerow([])

            writer.writerow([
                "APPLIANCE-WISE USAGE"
            ])

            writer.writerow([
                "Appliance",
                "Usage (kWh)"
            ])

            for appliance, units in appliance_data:

                writer.writerow([
                    appliance,
                    f"{float(units):.2f}"
                ])

        messagebox.showinfo(
            "Export Successful",
            "CSV report exported successfully."
        )

    except Exception as error:

        messagebox.showerror(
            "Export Error",
            f"Unable to export CSV.\n\n{error}"
        )


# =========================================================
# PDF EXPORT
# =========================================================

def export_pdf():

    monthly_data = get_monthly_usage()
    appliance_data = get_appliance_usage()
    total_units = get_total_usage()

    if not monthly_data and not appliance_data:

        messagebox.showwarning(
            "No Data",
            "There is no usage data available to export."
        )

        return

    file_path = filedialog.asksaveasfilename(
        title="Export PDF Report",
        defaultextension=".pdf",
        filetypes=[
            ("PDF Files", "*.pdf"),
            ("All Files", "*.*")
        ],
        initialfile="electricity_report.pdf"
    )

    if not file_path:
        return

    try:

        from reportlab.lib.pagesizes import A4
        from reportlab.platypus import (
            SimpleDocTemplate,
            Paragraph,
            Spacer,
            Table,
            TableStyle
        )
        from reportlab.lib import colors
        from reportlab.lib.styles import (
            getSampleStyleSheet
        )
        from reportlab.lib.enums import TA_CENTER

        document = SimpleDocTemplate(
            file_path,
            pagesize=A4,
            rightMargin=35,
            leftMargin=35,
            topMargin=35,
            bottomMargin=35
        )

        styles = getSampleStyleSheet()

        title_style = styles["Title"]
        title_style.alignment = TA_CENTER

        story = []

        # Title

        story.append(
            Paragraph(
                "Smart Home Electricity Monitor",
                title_style
            )
        )

        story.append(
            Spacer(1, 8)
        )

        story.append(
            Paragraph(
                "Electricity Usage Report",
                styles["Heading2"]
            )
        )

        story.append(
            Spacer(1, 15)
        )

        # Summary

        summary_data = [
            ["User ID", str(USER_ID)],
            [
                "Generated On",
                datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
            ],
            [
                "Total Usage",
                f"{total_units:.2f} kWh"
            ],
            [
                "Estimated Bill",
                f"Rs. "
                f"{calculate_slab_bill(total_units):.2f}"
            ],
            [
                "Consumption Status",
                get_consumption_status(total_units)
            ]
        ]

        summary_table = Table(
            summary_data,
            colWidths=[150, 330]
        )

        summary_table.setStyle(
            TableStyle([
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.5,
                    colors.grey
                ),
                (
                    "BACKGROUND",
                    (0, 0),
                    (0, -1),
                    colors.lightgrey
                ),
                (
                    "FONTNAME",
                    (0, 0),
                    (0, -1),
                    "Helvetica-Bold"
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    7
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    7
                )
            ])
        )

        story.append(
            summary_table
        )

        story.append(
            Spacer(1, 20)
        )

        # Monthly

        story.append(
            Paragraph(
                "Monthly Usage",
                styles["Heading2"]
            )
        )

        story.append(
            Spacer(1, 8)
        )

        monthly_table_data = [
            [
                "Month",
                "Units",
                "Bill",
                "Status"
            ]
        ]

        for month, units in monthly_data:

            units = float(units)

            monthly_table_data.append([
                month,
                f"{units:.2f} kWh",
                f"Rs. "
                f"{calculate_slab_bill(units):.2f}",
                get_consumption_status(units)
            ])

        monthly_table = Table(
            monthly_table_data,
            colWidths=[
                100,
                110,
                120,
                130
            ]
        )

        monthly_table.setStyle(
            TableStyle([
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.5,
                    colors.grey
                ),
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.lightgrey
                ),
                (
                    "FONTNAME",
                    (0, 0),
                    (-1, 0),
                    "Helvetica-Bold"
                ),
                (
                    "ALIGN",
                    (1, 1),
                    (-1, -1),
                    "CENTER"
                )
            ])
        )

        story.append(
            monthly_table
        )

        story.append(
            Spacer(1, 20)
        )

        # Appliance

        story.append(
            Paragraph(
                "Appliance-wise Usage",
                styles["Heading2"]
            )
        )

        story.append(
            Spacer(1, 8)
        )

        appliance_table_data = [
            [
                "Appliance",
                "Usage"
            ]
        ]

        for appliance, units in appliance_data:

            appliance_table_data.append([
                appliance,
                f"{float(units):.2f} kWh"
            ])

        appliance_table = Table(
            appliance_table_data,
            colWidths=[300, 160]
        )

        appliance_table.setStyle(
            TableStyle([
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.5,
                    colors.grey
                ),
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.lightgrey
                ),
                (
                    "FONTNAME",
                    (0, 0),
                    (-1, 0),
                    "Helvetica-Bold"
                ),
                (
                    "ALIGN",
                    (1, 1),
                    (1, -1),
                    "CENTER"
                )
            ])
        )

        story.append(
            appliance_table
        )

        story.append(
            Spacer(1, 25)
        )

        story.append(
            Paragraph(
                "Generated by Smart Home Electricity Monitor.",
                styles["Normal"]
            )
        )

        document.build(
            story
        )

        messagebox.showinfo(
            "Export Successful",
            "PDF report exported successfully."
        )

    except ImportError:

        messagebox.showerror(
            "Missing Library",
            "ReportLab is not installed.\n\n"
            "Run:\n"
            "pip install reportlab"
        )

    except Exception as error:

        messagebox.showerror(
            "Export Error",
            f"Unable to export PDF.\n\n{error}"
        )


# =========================================================
# MAIN WINDOW
# =========================================================

root = tk.Tk()

root.title(
    "Smart Home Electricity Monitor - Reports"
)

root.geometry(
    "1150x780"
)

root.minsize(
    1000,
    680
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
    pady=(30, 10)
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
    text="▤  Electricity Reports",
    bg=BG,
    fg=TEXT,
    font=("Arial", 26, "bold")
).pack(
    anchor="w"
)


tk.Label(
    header_left,
    text=(
        "Analyze your electricity usage and "
        "generate detailed reports"
    ),
    bg=BG,
    fg=MUTED,
    font=("Arial", 11)
).pack(
    anchor="w",
    pady=5
)


record_count_label = tk.Label(
    header,
    text="0 Months  •  0 Appliances",
    bg=CARD,
    fg=ACCENT,
    font=("Arial", 10, "bold"),
    padx=16,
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
    pady=15
)


def create_card(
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

    tk.Label(
        card,
        text=icon,
        bg=CARD,
        fg=accent,
        font=("Arial", 22)
    ).pack(
        anchor="w",
        padx=18,
        pady=(15, 3)
    )

    tk.Label(
        card,
        text=title,
        bg=CARD,
        fg=MUTED,
        font=("Arial", 9, "bold")
    ).pack(
        anchor="w",
        padx=18
    )

    value_label = tk.Label(
        card,
        text=value,
        bg=CARD,
        fg=TEXT,
        font=("Arial", 19, "bold")
    )

    value_label.pack(
        anchor="w",
        padx=18,
        pady=(5, 15)
    )

    return value_label


total_usage_card = create_card(
    summary_frame,
    "⚡",
    "TOTAL USAGE",
    "0.00 kWh",
    ACCENT
)


bill_card = create_card(
    summary_frame,
    "₹",
    "ESTIMATED BILL",
    "₹0.00",
    GREEN
)


status_card = create_card(
    summary_frame,
    "◉",
    "CONSUMPTION STATUS",
    "LOW",
    ORANGE
)


create_card(
    summary_frame,
    "🔐",
    "REPORT SECURITY",
    "USER ONLY",
    PURPLE
)


# =========================================================
# ALERT
# =========================================================

alert_frame = tk.Frame(
    root,
    bg=CARD,
    highlightbackground=BORDER,
    highlightthickness=1
)

alert_frame.pack(
    fill="x",
    padx=36,
    pady=5
)


alert_label = tk.Label(
    alert_frame,
    text="",
    bg=CARD,
    fg=GREEN,
    font=("Arial", 10, "bold")
)

alert_label.pack(
    anchor="w",
    padx=18,
    pady=11
)


# =========================================================
# ACTION BUTTONS
# =========================================================

action_frame = tk.Frame(
    root,
    bg=BG
)

action_frame.pack(
    fill="x",
    padx=35,
    pady=15
)


tk.Label(
    action_frame,
    text="Report Actions",
    bg=BG,
    fg=TEXT,
    font=("Arial", 15, "bold")
).pack(
    side="left"
)


button_frame = tk.Frame(
    action_frame,
    bg=BG
)

button_frame.pack(
    side="right"
)


csv_button = tk.Button(
    button_frame,
    text="📊  Export CSV",
    command=export_csv,
    bg=GREEN,
    fg="white",
    activebackground=GREEN,
    activeforeground="white",
    relief="flat",
    bd=0,
    font=("Arial", 10, "bold"),
    cursor="hand2",
    padx=18,
    pady=9
)

csv_button.pack(
    side="left",
    padx=4
)


pdf_button = tk.Button(
    button_frame,
    text="📄  Export PDF",
    command=export_pdf,
    bg=RED,
    fg="white",
    activebackground=RED,
    activeforeground="white",
    relief="flat",
    bd=0,
    font=("Arial", 10, "bold"),
    cursor="hand2",
    padx=18,
    pady=9
)

pdf_button.pack(
    side="left",
    padx=4
)


refresh_button = tk.Button(
    button_frame,
    text="↻  Refresh",
    command=generate_report,
    bg=ACCENT,
    fg="#082F49",
    activebackground=ACCENT,
    activeforeground="#082F49",
    relief="flat",
    bd=0,
    font=("Arial", 10, "bold"),
    cursor="hand2",
    padx=18,
    pady=9
)

refresh_button.pack(
    side="left",
    padx=4
)


# =========================================================
# CONTENT AREA
# =========================================================

content_frame = tk.Frame(
    root,
    bg=BG
)

content_frame.pack(
    fill="both",
    expand=True,
    padx=35
)


# =========================================================
# MONTHLY CARD
# =========================================================

monthly_card = tk.Frame(
    content_frame,
    bg=CARD,
    highlightbackground=BORDER,
    highlightthickness=1
)

monthly_card.pack(
    fill="both",
    expand=True,
    pady=5
)


tk.Label(
    monthly_card,
    text="📅  Monthly Usage",
    bg=CARD,
    fg=TEXT,
    font=("Arial", 14, "bold")
).pack(
    anchor="w",
    padx=18,
    pady=(15, 10)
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
    "Report.Treeview",
    background="#0F172A",
    foreground=TEXT,
    fieldbackground="#0F172A",
    rowheight=35,
    borderwidth=0,
    font=("Arial", 9)
)

style.configure(
    "Report.Treeview.Heading",
    background="#334155",
    foreground=TEXT,
    font=("Arial", 9, "bold"),
    relief="flat"
)

style.map(
    "Report.Treeview",
    background=[
        ("selected", "#075985")
    ],
    foreground=[
        ("selected", "white")
    ]
)


monthly_container = tk.Frame(
    monthly_card,
    bg=CARD
)

monthly_container.pack(
    fill="both",
    expand=True,
    padx=18,
    pady=(0, 18)
)


monthly_tree = ttk.Treeview(
    monthly_container,
    columns=(
        "Month",
        "Units",
        "Bill",
        "Status"
    ),
    show="headings",
    selectmode="browse",
    style="Report.Treeview"
)


monthly_tree.heading(
    "Month",
    text="Month"
)

monthly_tree.heading(
    "Units",
    text="Consumption"
)

monthly_tree.heading(
    "Bill",
    text="Estimated Bill"
)

monthly_tree.heading(
    "Status",
    text="Status"
)


monthly_tree.column(
    "Month",
    width=180,
    anchor="center"
)

monthly_tree.column(
    "Units",
    width=220,
    anchor="center"
)

monthly_tree.column(
    "Bill",
    width=220,
    anchor="center"
)

monthly_tree.column(
    "Status",
    width=200,
    anchor="center"
)


monthly_tree.pack(
    side="left",
    fill="both",
    expand=True
)


monthly_scrollbar = ttk.Scrollbar(
    monthly_container,
    orient="vertical",
    command=monthly_tree.yview
)

monthly_scrollbar.pack(
    side="right",
    fill="y"
)

monthly_tree.configure(
    yscrollcommand=monthly_scrollbar.set
)


# =========================================================
# APPLIANCE CARD
# =========================================================

appliance_card = tk.Frame(
    content_frame,
    bg=CARD,
    highlightbackground=BORDER,
    highlightthickness=1
)

appliance_card.pack(
    fill="both",
    expand=True,
    pady=12
)


tk.Label(
    appliance_card,
    text="🏠  Appliance-wise Consumption",
    bg=CARD,
    fg=TEXT,
    font=("Arial", 14, "bold")
).pack(
    anchor="w",
    padx=18,
    pady=(15, 10)
)


appliance_container = tk.Frame(
    appliance_card,
    bg=CARD
)

appliance_container.pack(
    fill="both",
    expand=True,
    padx=18,
    pady=(0, 18)
)


appliance_tree = ttk.Treeview(
    appliance_container,
    columns=(
        "Appliance",
        "Units"
    ),
    show="headings",
    selectmode="browse",
    style="Report.Treeview"
)


appliance_tree.heading(
    "Appliance",
    text="Appliance"
)

appliance_tree.heading(
    "Units",
    text="Total Consumption"
)


appliance_tree.column(
    "Appliance",
    width=400,
    anchor="w"
)

appliance_tree.column(
    "Units",
    width=300,
    anchor="center"
)


appliance_tree.pack(
    side="left",
    fill="both",
    expand=True
)


appliance_scrollbar = ttk.Scrollbar(
    appliance_container,
    orient="vertical",
    command=appliance_tree.yview
)

appliance_scrollbar.pack(
    side="right",
    fill="y"
)

appliance_tree.configure(
    yscrollcommand=appliance_scrollbar.set
)


# =========================================================
# FOOTER
# =========================================================

footer = tk.Label(
    root,
    text=(
        "⚡ Smart Home Electricity Monitor  •  "
        "Reports are generated for the logged-in user"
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

generate_report()


# =========================================================
# START
# =========================================================

root.mainloop()