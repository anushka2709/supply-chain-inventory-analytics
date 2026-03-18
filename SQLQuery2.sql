USE SupplyChainDW;

CREATE TABLE Dim_Product(
Product_ID INT IDENTITY(1,1) PRIMARY KEY,
Product_Type VARCHAR(100),
SKU VARCHAR(100),
Price FLOAT
);

CREATE TABLE Dim_Supplier(
Supplier_ID INT IDENTITY(1,1) PRIMARY KEY,
Supplier_Name VARCHAR(100),
Location VARCHAR(100)
);

CREATE TABLE Dim_Date(
Date_ID INT IDENTITY(1,1) PRIMARY KEY,
Order_Date DATE,
Month INT,
Year INT
);

CREATE TABLE Fact_SupplyChain(
Fact_ID INT IDENTITY(1,1) PRIMARY KEY,
Product_ID INT,
Supplier_ID INT,
Date_ID INT,
Stock_Level INT,
Products_Sold INT,
Revenue FLOAT,
Shipping_Time INT,
Order_Quantity INT,

FOREIGN KEY(Product_ID) REFERENCES Dim_Product(Product_ID),
FOREIGN KEY(Supplier_ID) REFERENCES Dim_Supplier(Supplier_ID),
FOREIGN KEY(Date_ID) REFERENCES Dim_Date(Date_ID)
);