import tkinter as tk
from tkinter import ttk, messagebox
from pymongo import MongoClient

assets_data = []
total_assets = 0
total_departments = 0
total_maintenance = 0
active_assets = 0

type_counts = {}
department_names = {}
db_error = None

try:
    client = MongoClient(
        "mongodb://localhost:27017",
        serverSelectionTimeoutMS=5000
    )

    client.admin.command("ping")

    db = client["IT_Assets"]

    assets_collection = db["Assets"]
    departments_collection = db["Departments"]
    maintenance_collection = db["Maintenance"]

    total_assets = assets_collection.count_documents({})
    total_departments = departments_collection.count_documents({})
    total_maintenance = maintenance_collection.count_documents({})
    active_assets = assets_collection.count_documents(
        {"status": "Active"}
    )
    maintenance_assets = assets_collection.count_documents({"status": "Maintenance"})
    available_assets = assets_collection.count_documents({"status": "Available"})
    assets_data = list(
        assets_collection.find().sort("asset_id", 1)
    )

    for department in departments_collection.find():
        department_names[department.get("department_id")] = (
            department.get("department_name", "Unknown")
        )

    type_counts = {
        item["_id"]: item["count"]
        for item in assets_collection.aggregate([
            {
                "$group": {
                    "_id": "$device_type",
                    "count": {"$sum": 1}
                }
            }
        ])
    }

    print("Database:", db.name)
    print("Collections:", db.list_collection_names())
    print("Assets count:", total_assets)
    print("Departments count:", total_departments)
    print("Maintenance count:", total_maintenance)

except Exception as e:
    db_error = str(e)
    print("DATABASE ERROR:", db_error)

root = tk.Tk()
root.title("IT Asset Management System")
root.geometry("1250x800")
root.minsize(1050, 700)
root.configure(bg="#F5F7FB")



NAVY = "#172554"
BLUE = "#2563EB"
BACKGROUND = "#F5F7FB"
WHITE = "#FFFFFF"
DARK = "#1E293B"
GRAY = "#64748B"


sidebar = tk.Frame(root, bg=NAVY, width=230)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

logo = tk.Label(
    sidebar,
    text="IT ASSET\nMANAGEMENT",
    font=("Arial", 17, "bold"),
    bg=NAVY,
    fg=WHITE,
    justify="left"
)
logo.pack(anchor="w", padx=25, pady=(35, 55))

pages = [
    "Dashboard",
    "Assets",
    "Departments",
    "Maintenance",
    "Reports"
]

nav_buttons = {}

main = tk.Frame(root, bg=BACKGROUND)
main.pack(side="right", fill="both", expand=True)


# Header

header = tk.Frame(main, bg=WHITE, height=90)
header.pack(fill="x")
header.pack_propagate(False)

page_title = tk.Label(
    header,
    text="Dashboard",
    font=("Arial", 22, "bold"),
    bg=WHITE,
    fg=DARK
)
page_title.pack(side="left", padx=30, pady=25)

welcome = tk.Label(
    header,
    text="IT Management",
    font=("Arial", 11),
    bg=WHITE,
    fg=GRAY
)
welcome.pack(side="right", padx=30)

dashboard = tk.Frame(main, bg=BACKGROUND)
assets_page = tk.Frame(main, bg=BACKGROUND)
reports_page = tk.Frame(main, bg=BACKGROUND)
reports_header = tk.Label(
    reports_page,
    text="Reports & Analytics",
    font=("Arial", 24, "bold"),
    bg=BACKGROUND,
    fg=DARK
)
reports_header.pack(anchor="w", padx=30, pady=25)

reports_cards = tk.Frame(reports_page, bg=BACKGROUND)
reports_cards.pack(fill="x", padx=30, pady=15)

report_items = [
    ("Active Assets", active_assets, BLUE),
    ("Under Maintenance", maintenance_assets, "#F59E0B"),
    ("Available Assets", available_assets, "#16A34A")
]

for title, value, color in report_items:
    card = tk.Frame(
        reports_cards,
        bg=WHITE,
        padx=25,
        pady=20,
        highlightbackground="#E2E8F0",
        highlightthickness=1
    )
    card.pack(side="left", fill="both", expand=True, padx=8)

    tk.Label(
        card,
        text=title,
        font=("Arial", 11),
        bg=WHITE,
        fg=GRAY
    ).pack(anchor="w")

    tk.Label(
        card,
        text=str(value),
        font=("Arial", 25, "bold"),
        bg=WHITE,
        fg=color
    ).pack(anchor="w", pady=8)


section_title = tk.Label(
    dashboard,
    text="Overview",
    font=("Arial", 17, "bold"),
    bg=BACKGROUND,
    fg=DARK
)
section_title.pack(anchor="w", padx=25, pady=(25, 15))


# Statistics Cards

cards_frame = tk.Frame(dashboard, bg=BACKGROUND)
cards_frame.pack(fill="x", padx=18, pady=(0, 25))

stats = [
    ("Total Assets", total_assets, "#2563EB"),
    ("Departments", total_departments, "#0D9488"),
    ("Maintenance Records", total_maintenance, "#D97706"),
    ("Active Assets", active_assets, "#7C3AED")
]

for index, (name, value, color) in enumerate(stats):

    card = tk.Frame(
        cards_frame,
        bg=WHITE,
        highlightbackground="#E2E8F0",
        highlightthickness=1
    )

    card.grid(
        row=0,
        column=index,
        padx=7,
        sticky="nsew"
    )

    cards_frame.grid_columnconfigure(index, weight=1)

    tk.Frame(
        card,
        bg=color,
        height=5
    ).pack(fill="x")

    tk.Label(
        card,
        text=name,
        font=("Arial", 10),
        bg=WHITE,
        fg=GRAY
    ).pack(anchor="w", padx=15, pady=(18, 8))

    tk.Label(
        card,
        text=str(value),
        font=("Arial", 25, "bold"),
        bg=WHITE,
        fg=DARK
    ).pack(anchor="w", padx=15, pady=(0, 18))


# Dashboard Lower Section

lower = tk.Frame(dashboard, bg=BACKGROUND)
lower.pack(fill="both", expand=True, padx=25, pady=(0, 15))

lower.grid_columnconfigure(0, weight=3)
lower.grid_columnconfigure(1, weight=2)
lower.grid_rowconfigure(0, weight=1)


# Recent Assets Table

table_panel = tk.Frame(
    lower,
    bg=WHITE,
    highlightbackground="#E2E8F0",
    highlightthickness=1
)

table_panel.grid(
    row=0,
    column=0,
    sticky="nsew",
    padx=(0, 10)
)

tk.Label(
    table_panel,
    text="Recent IT Assets",
    font=("Arial", 15, "bold"),
    bg=WHITE,
    fg=DARK
).pack(anchor="w", padx=18, pady=18)


# Table Style

style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Treeview",
    background=WHITE,
    foreground=DARK,
    rowheight=35,
    fieldbackground=WHITE,
    font=("Arial", 10),
    borderwidth=0
)

style.configure(
    "Treeview.Heading",
    background="#EFF4FA",
    foreground=DARK,
    font=("Arial", 10, "bold"),
    relief="flat"
)

style.map(
    "Treeview",
    background=[("selected", "#DBEAFE")],
    foreground=[("selected", DARK)]
)


columns = (
    "Asset ID",
    "Device Name",
    "Device Type",
    "Status"
)

tree = ttk.Treeview(
    table_panel,
    columns=columns,
    show="headings",
    height=10
)

for column in columns:
    tree.heading(column, text=column)
    tree.column(column, width=115, anchor="center")

tree.pack(
    fill="both",
    expand=True,
    padx=15,
    pady=(0, 15)
)

tree.tag_configure("active", foreground="#059669")
tree.tag_configure("maintenance", foreground="#D97706")
tree.tag_configure("available", foreground="#2563EB")

for asset in assets_data:

    status = asset.get("status", "")

    if status == "Active":
        tag = "active"
    elif status == "Maintenance":
        tag = "maintenance"
    else:
        tag = "available"

    tree.insert(
        "",
        "end",
        values=(
            asset.get("asset_id", ""),
            asset.get("device_name", ""),
            asset.get("device_type", ""),
            status
        ),
        tags=(tag,)
    )


# Assets by Type Chart

chart_panel = tk.Frame(
    lower,
    bg=WHITE,
    highlightbackground="#E2E8F0",
    highlightthickness=1
)

chart_panel.grid(
    row=0,
    column=1,
    sticky="nsew",
    padx=(10, 0)
)

tk.Label(
    chart_panel,
    text="Assets by Type",
    font=("Arial", 15, "bold"),
    bg=WHITE,
    fg=DARK
).pack(anchor="w", padx=18, pady=18)

chart = tk.Canvas(
    chart_panel,
    bg=WHITE,
    highlightthickness=0,
    height=260
)

chart.pack(fill="both", expand=True, padx=15, pady=10)

colors = ["#2563EB", "#0D9488", "#D97706"]

max_value = max(type_counts.values(), default=1)

for index, (device_type, count) in enumerate(type_counts.items()):

    y = 35 + index * 65
    bar_width = int((count / max_value) * 170)

    chart.create_text(
        5,
        y,
        text=str(device_type),
        anchor="w",
        fill=DARK,
        font=("Arial", 10, "bold")
    )

    chart.create_rectangle(
        5,
        y + 20,
        5 + bar_width,
        y + 38,
        fill=colors[index % len(colors)],
        outline=""
    )

    chart.create_text(
        190,
        y + 29,
        text=str(count),
        fill=GRAY,
        font=("Arial", 10, "bold")
    )

       
assets_header = tk.Frame(assets_page, bg=BACKGROUND)
assets_header.pack(fill="x", padx=30, pady=25)

tk.Label(
    assets_header,
    text="IT Assets",
    font=("Arial", 22, "bold"),
    bg=BACKGROUND,
    fg=DARK
).pack(anchor="w")

tk.Label(
    assets_header,
    text="Manage and monitor all IT assets",
    font=("Arial", 10),
    bg=BACKGROUND,
    fg=GRAY
).pack(anchor="w", pady=(5, 0))

assets_controls = tk.Frame(assets_page, bg=BACKGROUND)
assets_controls.pack(fill="x", padx=30, pady=10)

search_var = tk.StringVar()
status_var = tk.StringVar(value="All")

search_entry = tk.Entry(
    assets_controls,
    textvariable=search_var,
    font=("Arial", 11),
    width=30
)
search_entry.pack(side="left", padx=(0, 10), ipady=7)

def search_assets():
    query = search_var.get().strip().lower()
    selected_status = status_var.get()

    for item in assets_tree.get_children():
        assets_tree.delete(item)

    for asset in assets_data:
        department_name = department_names.get(
            asset.get("department_id"), "Unknown"
        )

        values = (
            asset.get("asset_id", ""),
            asset.get("device_name", ""),
            asset.get("device_type", ""),
            department_name,
            asset.get("status", "")
        )

        matches_search = any(
            query in str(value).lower() for value in values
        )

        matches_status = (
            selected_status == "All"
            or asset.get("status") == selected_status
        )

        if matches_search and matches_status:
            assets_tree.insert("", "end", values=values)

search_button = tk.Button(
    assets_controls,
    text="Search",
    font=("Arial", 10, "bold"),
    bg=BLUE,
    fg=WHITE,
    command=search_assets
)

status_filter = ttk.Combobox(
    assets_controls,
    textvariable=status_var,
    values=["All", "Active", "Maintenance", "Available"],
    state="readonly",
    width=18
)
status_filter.pack(side="left", padx=10)

status_filter.bind(
    "<<ComboboxSelected>>",
    lambda event: search_assets()
)

# Assets Table Container

assets_table_frame = tk.Frame(
    assets_page,
    bg=WHITE,
    highlightbackground="#E2E8F0",
    highlightthickness=1
)

assets_table_frame.pack(
    fill="both",
    expand=True,
    padx=30,
    pady=10
)

tk.Label(
    assets_table_frame,
    text="All IT Assets",
    font=("Arial", 15, "bold"),
    bg=WHITE,
    fg=DARK
).pack(anchor="w", padx=18, pady=18)

search_button.pack(side="left", padx=10, ipadx=15, ipady=5)
status_var = tk.StringVar(value="All")


# Assets Table Columns
asset_columns = (
    "Asset ID",
    "Device Name",
    "Device Type",
    "Department",
    "Status"
)

assets_tree = ttk.Treeview(
    assets_table_frame,
    columns=asset_columns,
    show="headings",
    height=15
)

for column in asset_columns:
    assets_tree.heading(column, text=column)
    assets_tree.column(column, width=150, anchor="center")

assets_tree.pack(
    fill="both",
    expand=True,
    padx=15,
    pady=(0, 15)
)

# Load Assets into the Table
for asset in assets_data:

    department_id = asset.get("department_id")
    department_name = department_names.get(
        department_id,
        "Unknown"
    )

    assets_tree.insert(
        "",
        "end",
        values=(
            asset.get("asset_id", ""),
            asset.get("device_name", ""),
            asset.get("device_type", ""),
            department_name,
            asset.get("status", "")
        )
    )


if db_error:
    status_text = "● Database disconnected"
    status_color = "#DC2626"
else:
    status_text = "● Database connected"
    status_color = "#059669"

database_status = tk.Label(
    main,
    text=status_text,
    font=("Arial", 9),
    bg=BACKGROUND,
    fg=status_color
)

database_status.pack(anchor="e", padx=30, pady=(0, 12))

# Departments Page
departments_page = tk.Frame(
  main,
    bg=BACKGROUND
)

maintenance_page = tk.Frame(
    main,
    bg=BACKGROUND
)

departments_header = tk.Label(
    departments_page,
    text="All Departments",
    font=("Arial", 22, "bold"),
    bg=BACKGROUND,
    fg=DARK
)

departments_header.pack(anchor="w", padx=30, pady=25)

# Departments Table
departments_table = ttk.Treeview(
    departments_page,
    columns=("Department ID", "Department Name"),
    show="headings",
    height=10
)

departments_table.heading("Department ID", text="Department ID")
departments_table.heading("Department Name", text="Department Name")
departments_table.column("Department ID", width=150, anchor="center")
departments_table.column("Department Name", width=250, anchor="center")

departments_table.pack(
    fill="both",
    expand=True,
    padx=30,
    pady=10
)


maintenance_header = tk.Label(
    maintenance_page,
    text="Maintenance Records",
    font=("Arial", 22, "bold"),
    bg=BACKGROUND,
    fg=DARK
)

maintenance_header.pack(anchor="w", padx=30, pady=25)


maintenance_table = ttk.Treeview(
    maintenance_page,
    columns=("Asset ID", "Description", "Date", "Status"),
    show="headings",
    height=12
)

maintenance_table.heading("Asset ID", text="Asset ID")
maintenance_table.heading("Description", text="Description")
maintenance_table.heading("Date", text="Date")
maintenance_table.heading("Status", text="Status")

maintenance_table.column("Asset ID", width=130, anchor="center")
maintenance_table.column("Description", width=300, anchor="center")
maintenance_table.column("Date", width=150, anchor="center")
maintenance_table.column("Status", width=150, anchor="center")

maintenance_table.pack(
    fill="both",
    expand=True,
    padx=30,
    pady=10
)

for record in maintenance_collection.find():
    maintenance_table.insert(
        "",
        "end",
        values=(
            record.get("asset_id", ""),
            record.get("description", ""),
            record.get("maintenance_date", ""),
            record.get("status", "")
        )
    )

# Load Departments

for department in db["Departments"].find():
    departments_table.insert(
        "",
        "end",
        values=(
            department.get("department_id", ""),
            department.get("department_name", "")
        )
    )

def open_page(page):

    dashboard.pack_forget()
    assets_page.pack_forget()
    departments_page.pack_forget()
    maintenance_page.pack_forget()
    reports_page.pack_forget()

    if page == "Dashboard":
        dashboard.pack(
            fill="both",
            expand=True,
            padx=0,
            pady=0
        )

    elif page == "Departments":
        departments_page.pack(
            fill="both",
            expand=True
        )

    elif page == "Assets":
        assets_page.pack(
            fill="both",
            expand=True
        )

    elif page == "Maintenance":
        maintenance_page.pack(
            fill="both",
            expand=True
        )

    elif page == "Reports":
        reports_page.pack(
            fill="both",
            expand=True
        )

        page_title.config(text=page)

    for name, button in nav_buttons.items():
        if name == page:
            button.config(bg=BLUE, fg=WHITE)
        else:
            button.config(bg="#233765", fg="#CBD5E1")


for page in pages:
    button = tk.Button(
        sidebar,
        text=page,
        font=("Arial", 11, "bold"),
        bg="#233765",
        fg="#CBD5E1",
        activebackground=BLUE,
        activeforeground=WHITE,
        relief="flat",
        cursor="hand2",
        anchor="w",
        command=lambda p=page: open_page(p)
    )

    button.pack(fill="x", padx=15, pady=5, ipady=8)
    nav_buttons[page] = button

open_page("Dashboard")

root.mainloop()


