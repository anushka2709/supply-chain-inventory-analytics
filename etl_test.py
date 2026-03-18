import pandas as pd
df = pd.read_csv("supply_chain.csv")
print(df.head())

print(df.columns)
print(df.info())
print(df.describe())

# cols = [
#     "Project Code",
#     "Item Description",
#     "Unit of Measure (Per Pack)",
#     "Pack Price",
#     "Unit Price",
#     "Manufacturing Site",
#     "Source System",
#     "Weight (Kilograms)",
#     "Freight Cost (USD)",
#     "Line Item Insurance (USD)",
#     "Load_Date"
# ]

# df = df[cols]
# print(df.head())
# df["Load_Date"] = pd.to_datetime(df["Load_Date"])
# df = df.dropna()

# print(df.columns.tolist())
cols = [
    "Project Code",
    "Item Description",
    "Product Group",
    "Unit of Measure (Per Pack)",
    "Pack Price",
    "Unit Price",
    "Vendor",
    "Manufacturing Site",
    "Shipment Mode",
    "Delivered to Client Date",
    "Line Item Quantity",
    "Line Item Value",
    "Weight (Kilograms)",
    "Freight Cost (USD)",
    "Line Item Insurance (USD)"
]

df = df[cols]
df["Delivered to Client Date"] = pd.to_datetime(
    df["Delivered to Client Date"]
)
df["Weight (Kilograms)"] = pd.to_numeric(
    df["Weight (Kilograms)"],
    errors="coerce"
)
df = df.dropna()


df["Delivered to Client Date"] = pd.to_datetime(df["Delivered to Client Date"])

df = df.dropna()

print(df.head())

import pyodbc
conn = pyodbc.connect(
    "DRIVER={SQL Server};"
    "SERVER=localhost\\SQLEXPRESS;"
    "DATABASE=SupplyChainDW;"
    "Trusted_Connection=yes;"
)
cursor = conn.cursor()

print("Connected to SQL")

product_df = df[[
    "Project Code",
    "Item Description",
    "Product Group",
    "Unit of Measure (Per Pack)",
    "Pack Price",
    "Unit Price"
]].drop_duplicates()

for index, row in product_df.iterrows():
    cursor.execute("""
        INSERT INTO Dim_Product
        (Product_Type, SKU, Price)
        VALUES (?, ?, ?)
    """, row["Product Group"], row["Item Description"], row["Unit Price"])

conn.commit()

print("Product Dimension Loaded")

supplier_df = df[[
    "Vendor",
    "Manufacturing Site"
]].drop_duplicates()

for index, row in supplier_df.iterrows():
    cursor.execute("""
        INSERT INTO Dim_Supplier
        (Supplier_Name, Location)
        VALUES (?, ?)
    """, row["Vendor"], row["Manufacturing Site"])

conn.commit()

print("Supplier Dimension Loaded")

date_df = df[[
    "Delivered to Client Date"
]].drop_duplicates()

date_df["Month"] = date_df["Delivered to Client Date"].dt.month
date_df["Year"] = date_df["Delivered to Client Date"].dt.year

for index, row in date_df.iterrows():
    cursor.execute("""
        INSERT INTO Dim_Date
        (Order_Date, Month, Year)
        VALUES (?, ?, ?)
    """, row["Delivered to Client Date"], row["Month"], row["Year"])

conn.commit()

print("Date Dimension Loaded")

for index, row in df.iterrows():

    # Product ID fetch
    cursor.execute("""
        SELECT Product_ID FROM Dim_Product
        WHERE SKU = ?
    """, row["Item Description"])
    product_id = cursor.fetchone()[0]

    # Supplier ID fetch
    cursor.execute("""
        SELECT Supplier_ID FROM Dim_Supplier
        WHERE Supplier_Name = ?
    """, row["Vendor"])
    supplier_id = cursor.fetchone()[0]

    # Date ID fetch
    cursor.execute("""
        SELECT Date_ID FROM Dim_Date
        WHERE Order_Date = ?
    """, row["Delivered to Client Date"])
    date_id = cursor.fetchone()[0]

    # Insert Fact
    cursor.execute("""
        INSERT INTO Fact_SupplyChain
        (Product_ID, Supplier_ID, Date_ID,
         Stock_Level, Products_Sold, Revenue,
         Shipping_Time, Order_Quantity)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """,
        product_id,
        supplier_id,
        date_id,
        row["Line Item Quantity"],
        row["Line Item Quantity"],
        row["Line Item Value"],
        row["Weight (Kilograms)"],
        row["Line Item Quantity"]
    )

conn.commit()

print("FACT TABLE LOADED")

