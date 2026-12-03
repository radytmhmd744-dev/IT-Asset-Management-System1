
import pandas as pd
import matplotlib.pyplot as plt
from pymongo import MongoClient

# 1. Connect to MongoDB
def connect_database():
    try:
        client = MongoClient(
            "mongodb://localhost:27017",
            serverSelectionTimeoutMS=5000
        )

        client.admin.command("ping")

        db = client["IT_Assets"]

        print("Connected to MongoDB successfully!")

        return db

    except Exception as e:
        print("Connection failed:", e)
        return None


# 2. Add Departments
def add_departments(db):

    departments = [
        {"department_id": 1, "department_name": "IT"},
        {"department_id": 2, "department_name": "HR"},
        {"department_id": 3, "department_name": "Finance"},
        {"department_id": 4, "department_name": "Operations"},
        {"department_id": 5, "department_name": "Sales"}
    ]

    collection = db["Departments"]

    for department in departments:
        collection.update_one(
            {"department_id": department["department_id"]},
            {"$set": department},
            upsert=True
        )

    print("5 departments added successfully!")


# 3. Add 30 Assets
def add_assets(db):

    collection = db["Assets"]

    device_types = ["Laptop", "Desktop", "Printer"]
    statuses = ["Active", "Maintenance", "Available"]

    for i in range(1, 31):

        device_type = device_types[(i - 1) % 3]

        asset = {
            "asset_id": f"AST-{i:03}",
            "device_name": f"{device_type} {i}",
            "device_type": device_type,
            "department_id": ((i - 1) % 5) + 1,
            "status": statuses[(i - 1) % 3],
            "specifications": {
                "RAM": "16GB" if device_type != "Printer" else "N/A",
                "Storage": "512GB" if device_type != "Printer" else "N/A"
            }
        }

        collection.update_one(
            {"asset_id": asset["asset_id"]},
            {"$set": asset},
            upsert=True
        )

    print("30 assets added successfully!")



# 4. Add Maintenance Records
def add_maintenance(db):

    collection = db["Maintenance"]

    maintenance_records = [
        {
            "maintenance_id": i,
            "asset_id": f"AST-{i:03}",
            "issue": "Hardware Problem",
            "maintenance_date": "2026-12-01",
            "cost": 250 + (i * 10),
            "status": "Completed"
        }
        for i in range(1, 16)
    ]

    for record in maintenance_records:
        collection.update_one(
            {"maintenance_id": record["maintenance_id"]},
            {"$set": record},
            upsert=True
        )

    print("15 maintenance records added successfully!")



# 5. View All Assets
def view_assets(db):

    collection = db["Assets"]

    assets = collection.find()

    for asset in assets:
        print(asset)


# 6. Find One Asset
def find_asset(db):

    collection = db["Assets"]

    asset = collection.find_one({"asset_id": "AST-001"})

    print("Search Result:")
    print(asset)


# Update Asset
def update_asset(db):
    collection = db["Assets"]

    result = collection.update_one(
        {"asset_id": "AST-001"},
        {"$set": {"status": "Maintenance"}}
    )

    print("Updated assets:", result.modified_count)




# Add New Asset
def add_new_asset(db):
    collection = db["Assets"]

    new_asset = {
        "asset_id": "AST-031",
        "department_id": 1,
        "device_name": "Laptop 31",
        "device_type": "Laptop",
        "specifications": {
            "RAM": "16GB",
            "Storage": "512GB"
        },
        "status": "Available"
    }

    result = collection.insert_one(new_asset)

    print("New asset added:", result.inserted_id)



# Delete Test Asset
def delete_asset(db):
    collection = db["Assets"]

    result = collection.delete_many(
        {"asset_id": "AST-031"}
    )

    print("Deleted assets:", result.deleted_count)


# Count Assets By Type
def count_assets_by_type(db):
    collection = db["Assets"]

    pipeline = [
        {
            "$group": {
                "_id": "$device_type",
                "total": {"$sum": 1}
            }
        }
    ]

    results = collection.aggregate(pipeline)

    print("Assets By Type:")

    for result in results:
        print(result)


# Count Assets By Status
def count_assets_by_status(db):
    collection = db["Assets"]

    pipeline = [
        {
            "$group": {
                "_id": "$status",
                "total": {"$sum": 1}
            }
        }
    ]

    results = collection.aggregate(pipeline)

    print("Assets By Status:")

    for result in results:
        print(result)






# Count Assets By Department
def count_assets_by_department(db):
    collection = db["Assets"]

    pipeline = [
        {
            "$group": {
                "_id": "$department_id",
                "total": {"$sum": 1}
            }
        },
        {
            "$sort": {"_id": 1}
        }
    ]

    results = collection.aggregate(pipeline)

    print("Assets By Department:")

    for result in results:
        print(result)



        # Join Assets With Departments
def assets_by_department_name(db):
    collection = db["Assets"]

    pipeline = [
        {
            "$lookup": {
                "from": "Departments",
                "localField": "department_id",
                "foreignField": "department_id",
                "as": "department_info"
            }
        },
        {
            "$unwind": "$department_info"
        },
        {
            "$group": {
                "_id": "$department_info.department_name",
                "total_assets": {"$sum": 1}
            }
        },
        {
            "$sort": {"_id": 1}
        }
    ]

    results = collection.aggregate(pipeline)

    print("Assets By Department Name:")

    for result in results:
        print(result)


        # Find Assets In Maintenance
def find_assets_in_maintenance(db):
    collection = db["Assets"]

    pipeline = [
        {
            "$match": {
                "status": "Maintenance"
            }
        },
        {
            "$project": {
                "_id": 0,
                "asset_id": 1,
                "device_name": 1,
                "device_type": 1,
                "status": 1
            }
        }
    ]

    results = collection.aggregate(pipeline)

    print("Assets In Maintenance:")

    for result in results:
        print(result)


        # Sort Assets By ID
def sort_assets_by_id(db):
    collection = db["Assets"]

    pipeline = [
        {
            "$sort": {
                "asset_id": 1
            }
        },
        {
            "$project": {
                "_id": 0,
                "asset_id": 1,
                "device_name": 1,
                "status": 1
            }
        }
    ]

    results = collection.aggregate(pipeline)

    print("Assets Sorted By ID:")

    for result in results:
        print(result)



        # Count Maintenance Records By Asset
def count_maintenance_by_asset(db):
    collection = db["Maintenance"]

    pipeline = [
        {
            "$group": {
                "_id": "$asset_id",
                "maintenance_count": {"$sum": 1}
            }
        },
        {
            "$sort": {
                "maintenance_count": -1
            }
        }
    ]

    results = collection.aggregate(pipeline)

    print("Maintenance Records By Asset:")

    for result in results:
        print(result)



    # Create Unique Index for Asset ID
def create_asset_index(db):
    collection = db["Assets"]

    result = collection.create_index(
        "asset_id",
        unique=True
    )

    print("Unique index created:", result)    




    # Test Duplicate Asset ID
def test_duplicate_asset(db):
    collection = db["Assets"]

    duplicate_asset = {
        "asset_id": "AST-001",
        "department_id": 1,
        "device_name": "Duplicate Laptop",
        "device_type": "Laptop",
        "specifications": {
            "RAM": "16GB",
            "Storage": "512GB"
        },
        "status": "Available"
    }

    try:
        collection.insert_one(duplicate_asset)
        print("Duplicate asset was added!")
    except Exception as e:
        print("Duplicate asset rejected successfully!")



        # Validate Asset Data
def validate_asset(asset):
    required_fields = [
        "asset_id",
        "device_name",
        "device_type",
        "status"
    ]

    for field in required_fields:
        if field not in asset or not asset[field]:
            print("Validation failed:", field, "is required")
            return False

    if asset["device_type"] not in ["Laptop", "Desktop", "Printer"]:
        print("Invalid device type")
        return False

    if asset["status"] not in ["Active", "Maintenance", "Available"]:
        print("Invalid asset status")
        return False

    print("Asset data is valid!")
    return True


# Test Data Validation
def test_validation():
    valid_asset = {
        "asset_id": "AST-100",
        "device_name": "Test Laptop",
        "device_type": "Laptop",
        "status": "Active"
    }

    invalid_asset = {
        "asset_id": "AST-101",
        "device_name": "Test Device",
        "device_type": "Mobile",
        "status": "Active"
    }

    print("Testing valid data:")
    validate_asset(valid_asset)

    print("Testing invalid data:")
    validate_asset(invalid_asset)

# Check Maintenance Records Relationship
def check_maintenance_assets(db):
    maintenance = db["Maintenance"]

    pipeline = [
        {
            "$lookup": {
                "from": "Assets",
                "localField": "asset_id",
                "foreignField": "asset_id",
                "as": "asset_info"
            }
        },
        {
            "$match": {
                "asset_info": {"$eq": []}
            }
        }
    ]

    results = list(maintenance.aggregate(pipeline))

    if results:
        print("Maintenance records with missing assets:")
        for record in results:
            print(record["asset_id"])
    else:
        print("All maintenance records are linked to existing assets!")



# Convert Assets to Pandas DataFrame
def analyze_assets(db):
    assets = list(db["Assets"].find({}, {"_id": 0}))

    df = pd.DataFrame(assets)

    print("\nAssets DataFrame:")
    print(df.head())

    print("\nTotal Assets:", len(df))

    print("\nAssets by Device Type:")
    print(df["device_type"].value_counts())

    print("\nAssets by Status:")
    print(df["status"].value_counts())

    df["device_type"].value_counts().plot(kind="bar")

    plt.title("Assets by Device Type")
    plt.xlabel("Device Type")
    plt.ylabel("Number of Assets")
    plt.tight_layout()
    plt.savefig("assets_by_type.png")
    plt.show()

    print("Device type chart saved successfully!")

    df.to_csv("assets_report.csv", index=False)
    print("\nAssets report exported successfully!")

    df["status"].value_counts().plot(kind="bar")

    plt.title("Assets by Status")
    plt.xlabel("Status")
    plt.ylabel("Number of Assets")
    plt.tight_layout()
    plt.savefig("assets_by_status.png")
    plt.show()

    print("Asset status chart saved successfully!")


    maintenance = list(db["Maintenance"].find({}, {"_id": 0}))

    maintenance_df = pd.DataFrame(maintenance)

    maintenance_df.plot(
        x="asset_id",
        y="cost",
        kind="bar",
        legend=False
    )

    plt.title("Maintenance Cost by Asset")
    plt.xlabel("Asset ID")
    plt.ylabel("Maintenance Cost")
    plt.xticks(rotation=90)
    plt.tight_layout()
    plt.savefig("maintenance_cost.png")
    plt.show()

    print("Maintenance cost chart saved successfully!")

# Main Program
def main():

    db = connect_database()

    if db is not None:
        add_departments(db)
        add_assets(db)
        add_maintenance(db)
        view_assets(db)
        find_asset(db)
        update_asset(db)
        add_new_asset(db)
        delete_asset(db)
        count_assets_by_type(db)
        count_assets_by_status(db)
        count_assets_by_department(db)
        assets_by_department_name(db)
        find_assets_in_maintenance(db)
        sort_assets_by_id(db)
        count_maintenance_by_asset(db)
        create_asset_index(db)
        test_duplicate_asset(db)
        test_validation()
        check_maintenance_assets(db)
        analyze_assets(db)


if __name__ == "__main__":
    main()
