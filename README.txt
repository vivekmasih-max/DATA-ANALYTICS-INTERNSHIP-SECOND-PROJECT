Coffee Sales Weekday Analysis — Streamlit app

Files:
- app.py: Streamlit dashboard
- requirements.txt: required Python libraries

Run:
1. Place CoffeeProjectData.csv in the same folder as app.py, OR upload it in the sidebar.
2. Install dependencies:
   pip install -r requirements.txt
3. Start the app:
   streamlit run app.py

Required CSV columns:
- Transaction_Date
- Revenue per transaction
- transaction_id

Calculation logic:
- Average revenue per weekday: sum revenue per calendar date, then average daily totals by weekday.
- Average transaction count per weekday: count distinct transaction_id per calendar date, then average daily counts by weekday.

Note:
The dashboard displays $ as the currency symbol. Change it in app.py if your data uses another currency.
