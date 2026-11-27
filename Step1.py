import pandas as pd

# 1. Load the transaction dataset
df = pd.read_csv('C:/SEMESTER4/PROJECT2/CoffeeProjectData.csv')

print("DATASET OVERVIEW")

#1. Check Data Types 
print(df.dtypes)

# 2. Validate transaction time format
parsed_time = pd.to_datetime(
    df["transaction_time"],
    format="%H:%M:%S",
    errors="coerce"
)

invalid_times = parsed_time.isna().sum()
print("\nInvalid transaction times:", invalid_times)

# 3. Check missing values
print("\nMissing values per column:")
print(df.isnull().sum())

# 4. Check duplicate rows and transaction IDs
print("\nDuplicate rows:", df.duplicated().sum())
print(
    "Duplicate transaction IDs:",
    df["transaction_id"].duplicated().sum()
)

# 5. Verify quantities and prices
print(
    "\nNon-positive quantities:",
    (df["transaction_qty"] <= 0).sum()
)

print(
    "Non-positive unit prices:",
    (df["unit_price"] <= 0).sum()
)

# 6. Create a validation summary
validation_summary = pd.DataFrame({
    "Check": [
        "Missing values",
        "Duplicate rows",
        "Duplicate transaction IDs",
        "Invalid transaction times",
        "Non-positive quantities",
        "Non-positive unit prices"
    ],
    "Issue_Count": [
        int(df.isnull().sum().sum()),
        int(df.duplicated().sum()),
        int(df["transaction_id"].duplicated().sum()),
        int(invalid_times),
        int((df["transaction_qty"] <= 0).sum()),
        int((df["unit_price"] <= 0).sum())
    ]
})

print("\nVALIDATION SUMMARY")
print(validation_summary.to_string(index=False))
