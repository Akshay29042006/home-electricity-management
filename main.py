import tkinter as tk
from tkinter import messagebox
import subprocess
import sys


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

USERNAME = (
    sys.argv[2]
    if len(sys.argv) > 2
    else "User"
)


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
# OPEN MODULE
# =========================================================

def open_module(module_name):

    try:

        subprocess.Popen([
            sys.executable,
            "-m",
            module_name,
            str(USER_ID)
        ])

    except Exception as error:

        messagebox.showerror(
            "Error",
            f"Unable to open module.\n\n{error}"
        )


# =========================================================
# LOGOUT
# =========================================================

def logout():

    confirm = messagebox.askyesno(
        "Logout",
        "Are you sure you want to logout?"
    )

    if confirm:

        root.destroy()

        subprocess.Popen([
            sys.executable,
            "login.py"
        ])


# =========================================================
# BUTTON HOVER EFFECT
# =========================================================

def add_hover(button):

    def on_enter(event):
        button.config(
            bg=CARD_HOVER
        )

    def on_leave(event):
        button.config(
            bg=SIDEBAR
        )

    button.bind(
        "<Enter>",
        on_enter
    )

    button.bind(
        "<Leave>",
        on_leave
    )


# =========================================================
# MAIN WINDOW
# =========================================================

root = tk.Tk()

root.title(
    "Smart Home Electricity Monitor"
)

root.geometry(
    "1200x750"
)

root.minsize(
    1050,
    650
)

root.configure(
    bg=BG
)


# =========================================================
# SIDEBAR
# =========================================================

sidebar = tk.Frame(
    root,
    bg=SIDEBAR,
    width=245
)

sidebar.pack(
    side="left",
    fill="y"
)

sidebar.pack_propagate(False)


# ---------------------------------------------------------
# LOGO
# ---------------------------------------------------------

logo_frame = tk.Frame(
    sidebar,
    bg=SIDEBAR
)

logo_frame.pack(
    fill="x",
    padx=20,
    pady=25
)


tk.Label(
    logo_frame,
    text="⚡",
    bg=SIDEBAR,
    fg=ACCENT,
    font=("Arial", 28, "bold")
).pack(
    side="left"
)


logo_text = tk.Frame(
    logo_frame,
    bg=SIDEBAR
)

logo_text.pack(
    side="left",
    padx=8
)


tk.Label(
    logo_text,
    text="SMART HOME",
    bg=SIDEBAR,
    fg=TEXT,
    font=("Arial", 12, "bold")
).pack(
    anchor="w"
)


tk.Label(
    logo_text,
    text="ELECTRICITY",
    bg=SIDEBAR,
    fg=ACCENT,
    font=("Arial", 9, "bold")
).pack(
    anchor="w"
)


# ---------------------------------------------------------
# NAVIGATION TITLE
# ---------------------------------------------------------

tk.Label(
    sidebar,
    text="MAIN MENU",
    bg=SIDEBAR,
    fg=MUTED,
    font=("Arial", 9, "bold")
).pack(
    anchor="w",
    padx=25,
    pady=(15, 8)
)


# =========================================================
# SIDEBAR BUTTON
# =========================================================

def create_nav_button(
    text,
    command,
    active=False
):

    bg_color = (
        CARD
        if active
        else SIDEBAR
    )

    button = tk.Button(
        sidebar,
        text=text,
        command=command,
        bg=bg_color,
        fg=TEXT,
        activebackground=CARD_HOVER,
        activeforeground=TEXT,
        relief="flat",
        bd=0,
        anchor="w",
        padx=20,
        font=("Arial", 11, "bold"),
        cursor="hand2"
    )

    button.pack(
        fill="x",
        padx=12,
        pady=4,
        ipady=9
    )

    add_hover(button)

    return button


# =========================================================
# NAVIGATION
# =========================================================

create_nav_button(
    "⌂   Dashboard",
    lambda: None,
    active=True
)

create_nav_button(
    "⚡   Appliances",
    lambda: open_module(
        "ui.appliances"
    )
)

create_nav_button(
    "◷   Usage History",
    lambda: open_module(
        "ui.history"
    )
)

create_nav_button(
    "▣   Analytics",
    lambda: open_module(
        "ui.dashboard"
    )
)

create_nav_button(
    "▤   Reports",
    lambda: open_module(
        "ui.reports"
    )
)


# =========================================================
# SIDEBAR BOTTOM
# =========================================================

bottom_sidebar = tk.Frame(
    sidebar,
    bg=SIDEBAR
)

bottom_sidebar.pack(
    side="bottom",
    fill="x",
    padx=12,
    pady=20
)


# User info

user_card = tk.Frame(
    bottom_sidebar,
    bg=CARD,
    highlightbackground=BORDER,
    highlightthickness=1
)

user_card.pack(
    fill="x",
    pady=(0, 10)
)


tk.Label(
    user_card,
    text="●",
    bg=CARD,
    fg=GREEN,
    font=("Arial", 14)
).pack(
    side="left",
    padx=10
)


user_info = tk.Frame(
    user_card,
    bg=CARD
)

user_info.pack(
    side="left",
    pady=10
)


tk.Label(
    user_info,
    text=USERNAME,
    bg=CARD,
    fg=TEXT,
    font=("Arial", 10, "bold")
).pack(
    anchor="w"
)


tk.Label(
    user_info,
    text="Online",
    bg=CARD,
    fg=GREEN,
    font=("Arial", 8)
).pack(
    anchor="w"
)


# Logout

logout_button = tk.Button(
    bottom_sidebar,
    text="⇥   Logout",
    command=logout,
    bg=SIDEBAR,
    fg=MUTED,
    activebackground=CARD_HOVER,
    activeforeground=TEXT,
    relief="flat",
    bd=0,
    anchor="w",
    padx=15,
    font=("Arial", 10, "bold"),
    cursor="hand2"
)

logout_button.pack(
    fill="x",
    ipady=7
)

add_hover(logout_button)


# =========================================================
# MAIN CONTENT
# =========================================================

content = tk.Frame(
    root,
    bg=BG
)

content.pack(
    side="right",
    fill="both",
    expand=True
)


# =========================================================
# HEADER
# =========================================================

header = tk.Frame(
    content,
    bg=BG
)

header.pack(
    fill="x",
    padx=35,
    pady=(30, 15)
)


# Header left

header_left = tk.Frame(
    header,
    bg=BG
)

header_left.pack(
    side="left"
)


tk.Label(
    header_left,
    text=f"Good Morning, {USERNAME} 👋",
    bg=BG,
    fg=TEXT,
    font=("Arial", 25, "bold")
).pack(
    anchor="w"
)


tk.Label(
    header_left,
    text="Monitor your home's electricity usage",
    bg=BG,
    fg=MUTED,
    font=("Arial", 11)
).pack(
    anchor="w",
    pady=5
)


# Online indicator

online_frame = tk.Frame(
    header,
    bg=CARD,
    highlightbackground=BORDER,
    highlightthickness=1
)

online_frame.pack(
    side="right",
    padx=5
)


tk.Label(
    online_frame,
    text="●",
    bg=CARD,
    fg=GREEN,
    font=("Arial", 12)
).pack(
    side="left",
    padx=(10, 4),
    pady=8
)


tk.Label(
    online_frame,
    text="SYSTEM ONLINE",
    bg=CARD,
    fg=TEXT,
    font=("Arial", 9, "bold")
).pack(
    side="left",
    padx=(0, 10)
)


# =========================================================
# OVERVIEW TITLE
# =========================================================

tk.Label(
    content,
    text="Overview",
    bg=BG,
    fg=TEXT,
    font=("Arial", 16, "bold")
).pack(
    anchor="w",
    padx=35,
    pady=(10, 10)
)


# =========================================================
# STAT CARDS
# =========================================================

cards_frame = tk.Frame(
    content,
    bg=BG
)

cards_frame.pack(
    fill="x",
    padx=30
)


def create_stat_card(
    parent,
    icon,
    title,
    value,
    subtitle,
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
        pady=(15, 5)
    )

    tk.Label(
        top,
        text=icon,
        bg=CARD,
        fg=accent,
        font=("Arial", 20)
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

    tk.Label(
        card,
        text=value,
        bg=CARD,
        fg=TEXT,
        font=("Arial", 20, "bold")
    ).pack(
        anchor="w",
        padx=18,
        pady=2
    )

    tk.Label(
        card,
        text=subtitle,
        bg=CARD,
        fg=MUTED,
        font=("Arial", 8)
    ).pack(
        anchor="w",
        padx=18,
        pady=(2, 15)
    )


create_stat_card(
    cards_frame,
    "⚡",
    "TOTAL USAGE",
    "View",
    "Open Analytics",
    ACCENT
)

create_stat_card(
    cards_frame,
    "₹",
    "ESTIMATED BILL",
    "View",
    "Open Reports",
    GREEN
)

create_stat_card(
    cards_frame,
    "🏠",
    "APPLIANCES",
    "Manage",
    "Add or update appliances",
    ORANGE
)

create_stat_card(
    cards_frame,
    "📊",
    "ANALYTICS",
    "View",
    "Consumption insights",
    RED
)


# =========================================================
# QUICK ACTIONS
# =========================================================

tk.Label(
    content,
    text="Quick Actions",
    bg=BG,
    fg=TEXT,
    font=("Arial", 16, "bold")
).pack(
    anchor="w",
    padx=35,
    pady=(30, 10)
)


quick_frame = tk.Frame(
    content,
    bg=BG
)

quick_frame.pack(
    fill="x",
    padx=30
)


def create_action_card(
    parent,
    icon,
    title,
    description,
    command
):

    card = tk.Frame(
        parent,
        bg=CARD,
        highlightbackground=BORDER,
        highlightthickness=1,
        cursor="hand2"
    )

    card.pack(
        side="left",
        fill="both",
        expand=True,
        padx=6
    )

    icon_label = tk.Label(
        card,
        text=icon,
        bg=CARD,
        fg=ACCENT,
        font=("Arial", 25)
    )

    icon_label.pack(
        pady=(18, 5)
    )

    tk.Label(
        card,
        text=title,
        bg=CARD,
        fg=TEXT,
        font=("Arial", 11, "bold")
    ).pack()

    tk.Label(
        card,
        text=description,
        bg=CARD,
        fg=MUTED,
        font=("Arial", 8),
        justify="center"
    ).pack(
        pady=(4, 18)
    )

    def enter(event):
        card.config(
            bg=CARD_HOVER
        )

        for child in card.winfo_children():
            child.config(
                bg=CARD_HOVER
            )

    def leave(event):
        card.config(
            bg=CARD
        )

        for child in card.winfo_children():
            child.config(
                bg=CARD
            )

    def click(event):
        command()

    card.bind(
        "<Enter>",
        enter
    )

    card.bind(
        "<Leave>",
        leave
    )

    card.bind(
        "<Button-1>",
        click
    )

    for child in card.winfo_children():
        child.bind(
            "<Enter>",
            enter
        )
        child.bind(
            "<Leave>",
            leave
        )
        child.bind(
            "<Button-1>",
            click
        )


create_action_card(
    quick_frame,
    "⚡",
    "Add Appliance",
    "Add a new electrical appliance",
    lambda: open_module(
        "ui.appliances"
    )
)

create_action_card(
    quick_frame,
    "◷",
    "Usage History",
    "View your recorded usage",
    lambda: open_module(
        "ui.history"
    )
)

create_action_card(
    quick_frame,
    "📊",
    "Analytics",
    "View consumption trends",
    lambda: open_module(
        "ui.dashboard"
    )
)

create_action_card(
    quick_frame,
    "📄",
    "Reports",
    "Generate CSV or PDF reports",
    lambda: open_module(
        "ui.reports"
    )
)


# =========================================================
# SMART INSIGHT
# =========================================================

insight_frame = tk.Frame(
    content,
    bg=CARD,
    highlightbackground=BORDER,
    highlightthickness=1
)

insight_frame.pack(
    fill="x",
    padx=36,
    pady=30
)


tk.Label(
    insight_frame,
    text="💡",
    bg=CARD,
    fg=ORANGE,
    font=("Arial", 25)
).pack(
    side="left",
    padx=18,
    pady=15
)


insight_text = tk.Frame(
    insight_frame,
    bg=CARD
)

insight_text.pack(
    side="left",
    pady=12
)


tk.Label(
    insight_text,
    text="Smart Energy Tip",
    bg=CARD,
    fg=TEXT,
    font=("Arial", 11, "bold")
).pack(
    anchor="w"
)


tk.Label(
    insight_text,
    text=(
        "Use Analytics to identify high-consuming appliances "
        "and reduce unnecessary electricity usage."
    ),
    bg=CARD,
    fg=MUTED,
    font=("Arial", 9)
).pack(
    anchor="w",
    pady=3
)


# =========================================================
# FOOTER
# =========================================================

footer = tk.Label(
    content,
    text="Smart Home Electricity Monitor  •  User Session Secure",
    bg=BG,
    fg="#64748B",
    font=("Arial", 8)
)

footer.pack(
    side="bottom",
    pady=12
)


# =========================================================
# START
# =========================================================

root.mainloop()