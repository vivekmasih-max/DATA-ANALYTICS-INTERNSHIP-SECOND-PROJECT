import pandas as pd

# 1. Load the transaction dataset
df = pd.read_csv('C:/SEMESTER4/PROJECT2/CoffeeProjectData.csv')

def get_time_bucket(hour):
    if pd.isna(hour):
        return "Unknown"
    elif 6 <= hour <= 11:
        return "Morning"
    elif 12 <= hour <= 16:
        return "Afternoon"
    elif 17 <= hour <= 21:
        return "Evening"
    else:
        return "Late hours"

df["Time_Bucket"] = df["Hour of day"].apply(get_time_bucket)
df.to_csv("updated_data.csv", index=False)
# 5. Day of week cannot be derived from the current dataset.
# No transaction date is available, so do not create a fake weekday.

# 6. Verify the newly created features
print(df[
    [
        "transaction_id",
        "transaction_time",
        "transaction_qty",
        "unit_price",
        "Revenue per transaction",
        "Hour of day",
        "Time_Bucket"
    ]
].head(10))

print("\nTIME-BUCKET ANALYSIS")


# 7. Summarize performance by time bucket
time_summary = (
    df.groupby("Time_Bucket", dropna=False)
      .agg(
          Transactions=("transaction_id", "nunique"),
          Total_Quantity=("transaction_qty", "sum"),
          Total_Revenue=("Revenue per transaction", "sum"),
          Average_Revenue=("Revenue per transaction", "mean")
      )
      .sort_values("Total_Revenue", ascending=False)
)
print(time_summary)

