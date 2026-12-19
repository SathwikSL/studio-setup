import pandas as pd

# 1. Load CSV file
df = pd.read_csv("sample_data/vendor_payments.csv")

# 2. Display first five records
print("\nFirst 5 Records:")
print(df.head())

# 3. Display dataset shape
print("\nDataset Shape:")
print(df.shape)

# 4. Display column data types
print("\nData Types:")
print(df.dtypes)

# 5. Check missing values
print("\nMissing Values:")
print(df.isnull().sum())

# 6. Statistical summary
print("\nStatistical Summary:")
print(df.describe())

# 7. Group by vendor
print("\nTotal Amount by Vendor:")
print(df.groupby("vendor_name")["amount"].sum())

# 8. Group by payment status
print("\nPayment Count by Status:")
print(df.groupby("status")["invoice_id"].count())

# 9. Convert date columns into datetime
date_columns = ["invoice_date", "due_date", "payment_date"]

for column in date_columns:
    df[column] = pd.to_datetime(df[column])

print("\nDate Conversion Completed")
print(df.dtypes)

# 10. Demonstrate merge operation
vendor_details = df[["vendor_id", "vendor_name"]].drop_duplicates()

payment_summary = df.groupby("vendor_id", as_index=False)["amount"].sum()

merged_data = pd.merge(
    vendor_details,
    payment_summary,
    on="vendor_id"
)

print("\nMerged Vendor Payment Data:")
print(merged_data)
