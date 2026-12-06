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

    print("Database:", db.name)
    print("Collections:", db.list_collection_names())
    print("Assets count:", assets_collection.count_documents({}))
    print("Departments count:", departments_collection.count_documents({}))
    print("Maintenance count:", maintenance_collection.count_documents({}))

    total_assets = assets_collection.count_documents({})
    total_departments = departments_collection.count_documents({})
    total_maintenance = maintenance_collection.count_documents({})
    active_assets = assets_collection.count_documents(
        {"status": "Active"}
    )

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

except Exception as e:
    db_error = str(e)
    print("DATABASE ERROR:", db_error)
    messagebox.showerror("Database Error", db_error)

    assets_data = list(
        assets_collection.find().sort("asset_id", 1).limit(10)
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

except Exception as e:
    db_error = str(e)
    print("DATABASE ERROR:", db_error)
    messagebox.showerror("Database Error", db_error)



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


def open_page(page):
    page_title.config(text=page)

    for name, button in nav_buttons.items():
        if name == page:
            button.config(bg=BLUE, fg=WHITE)
        else:
            button.config(bg="#233765", fg="#CBD5E1")


for page in pages:
    button = tk.Button(
        sidebar,
        text="   " + page,
        font=("Arial", 12),
        bg="#233765",
        fg="#CBD5E1",
        activebackground=BLUE,
        activeforeground=WHITE,
        relief="flat",
        bd=0,
        anchor="w",
        padx=15,
        pady=14,
        cursor="hand2",
        command=lambda p=page: open_page(p)
    )

    button.pack(fill="x", padx=15, pady=5)
    nav_buttons[page] = button




main = tk.Frame(root, bg=BACKGROUND)
main.pack(side="right", fill="both", expand=True)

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

open_page("Dashboard")




dashboard = tk.Frame(main, bg=BACKGROUND)
dashboard.pack(fill="both", expand=True, padx=25, pady=25)

section_title = tk.Label(
    dashboard,
    text="Overview",
    font=("Arial", 17, "bold"),
    bg=BACKGROUND,
    fg=DARK
)
section_title.pack(anchor="w", pady=(0, 15))




cards_frame = tk.Frame(dashboard, bg=BACKGROUND)
cards_frame.pack(fill="x", pady=(0, 25))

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




lower = tk.Frame(dashboard, bg=BACKGROUND)
lower.pack(fill="both", expand=True)

lower.grid_columnconfigure(0, weight=3)
lower.grid_columnconfigure(1, weight=2)
lower.grid_rowconfigure(0, weight=1)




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

tree.pack(fill="both", expand=True, padx=15, pady=(0, 15))

tree.tag_configure("active", foreground="#059669")
tree.tag_configure("maintenance", foreground="#D97706")

for asset in assets_data:

    status = asset.get("status", "")

    tag = "active" if status == "Active" else "maintenance"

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




if db_error:
    status_text = "Database disconnected"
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



root.mainloop()

