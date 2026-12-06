# IT Asset Management System

## Project Description
A Python-based IT Asset Management System using MongoDB to manage company IT assets and maintenance records.

## Technologies Used
- Python
- MongoDB
- PyMongo
- Pandas
- Matplotlib

## Main Features
- Connect to MongoDB database.
- Add, view, search, update, and delete assets.
- Manage departments and maintenance records.
- Search and filter assets.
- Use MongoDB Aggregation Pipeline.
- Validate asset data.
- Create a unique index for asset IDs.
- Analyze asset data using Pandas.
- Export asset reports to CSV.
- Generate charts for asset types, statuses, and maintenance costs.

## Database Collections
- Departments
- Assets
- Maintenance

## Installation
Install the required libraries:

```bash
pip install -r requirements.txt
```

Make sure MongoDB Community Server is installed and running.

## Run the Project

```bash
python main.py
```

## Generated Reports
- assets_report.csv
- assets_by_type.png
- assets_by_status.png
- maintenance_cost.png