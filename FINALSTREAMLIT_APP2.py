import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Afficionado Coffee Roasters",
    page_icon="☕",
    layout="wide"
)

# ============================================================
# LOAD DATA
# ============================================================

@st.cache_data
def load_data():
    df = pd.read_csv("C:/SEMESTER4/PROJECT2/CoffeeProjectData.csv")
   
    required_columns = [
        "Transaction_Date",
        "Revenue per transaction",
        "transaction_id",
        "store_location",
        "transaction_qty"
    ]

    missing = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            "Missing required columns: " + ", ".join(missing)
        )

    df["Transaction_Date"] = pd.to_datetime(
        df["Transaction_Date"], errors="coerce"
    )

    df["Revenue per transaction"] = pd.to_numeric(
        df["Revenue per transaction"], errors="coerce"
    )

    df["transaction_qty"] = pd.to_numeric(
        df["transaction_qty"], errors="coerce"
    )

    df = df.dropna(
        subset=[
            "Transaction_Date",
            "Revenue per transaction",
            "transaction_id",
            "store_location"
        ]
    ).copy()

    # Create week starting Monday
    df["Week Start"] = (
        df["Transaction_Date"]
        .dt.to_period("W-SUN")
        .dt.start_time
    )

    # Create date for daily aggregation
    df["Date"] = df["Transaction_Date"].dt.date

    return df

df = load_data()
# ============================================================

# SIDEBAR NAVIGATION

# ============================================================
st.sidebar.markdown("<br>", unsafe_allow_html=True)

st.sidebar.title("☰ MENU")


page = st.sidebar.radio(

    "",

    [

        "🏠 Home",

        "📈 Overall Sales Trend Dashboard",

        "📅 Day-of-week Performance Charts",

        "⏰ Hourly Demand Heatmaps",

        "📍 Location Comparison Panels"

    ]
)
st.sidebar.markdown("---")

# ============================================================

# HOME PAGE

# ============================================================



if page == "🏠 Home":

    st.title("☕ Afficionado Coffee Roasters")

    st.subheader("Sales Trend and Time-Based Performance Analysis")

    st.markdown("---")

    st.markdown(

        """

        ### Welcome



        This application provides a clear, evidence-based understanding of when sales occur at Afficionado Coffee Roasters. 
        
        By uncovering temporal demand patterns across days, hours, and locations, it equips management with actionable insights 
        
        to improve staffing efficiency, operational planning, and overall retail performance.


        - Primary Objectives

            • Identify overall sales trends across 2025

            • Determine busiest and slowest days of the week

            • Identify peak transaction hours

        - Secondary Objectives

            • Compare temporal demand patterns across store locations

            • Support staff scheduling and operational planning

            • Provide evidence-based explanations for observed patterns

        """

    )

    st.markdown("---")

    st.subheader("How the system works")


    col1, col2, col3, col4 = st.columns(4)


    with col1:

        st.markdown("### \n📈 Sales Analysis")
        st.caption("Analyze daily revenue, weekly performance, " "sales patterns, and store-level trends.")



    with col2:

        st.markdown("### \n📅 Day-of-week Performance Charts")
        st.caption("Compare average daily revenue with average daily " "transaction count for each day of the week.")


    with col3:

        st.markdown("### \n⏰ Hourly Demand Heatmaps")
        st.caption("Explore how customer transactions and " "sales revenue change throughout the day.")


    with col4:


        st.markdown("### \n📍 Location Comparison Panels")
        st.caption("Compare hourly customer demand, peak hours, " "and sales behaviour across coffee shop locations.")


    st.markdown("---")


    st.info("Use the menu on the left to move directly " "to any section of the application.")



if page == "📈 Overall Sales Trend Dashboard":
    # ============================================================
    # PAGE 1 CONFIGURATION📅 Day-of-week Performance Charts
    # ============================================================

    st.title("📈 Sales Trend Analysis")
    

    # ============================================================
    # SIDEBAR: STORE FILTER
    # ============================================================

    with st.sidebar:

        all_stores = sorted(
            df["store_location"].dropna().unique().tolist()
        )

        selected_stores = st.multiselect(
            "Store Location Filter",
            options=all_stores,
            default=all_stores
        )


    # All dates are included; only store selection filters data.
    filtered = df[
        df["store_location"].isin(selected_stores)
    ].copy()

    if filtered.empty:
        st.warning(
            "No data found. Please select at least one store."
        )
        st.stop()


    # ============================================================
    # KPI SUMMARY
    # ============================================================

    total_revenue = filtered["Revenue per transaction"].sum()

    total_transactions = (
        filtered["transaction_id"].nunique()
    )

    total_quantity = filtered["transaction_qty"].sum()

    average_transaction_value = (
        total_revenue / total_transactions
        if total_transactions > 0 else 0
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Revenue",
        f"${total_revenue:,.2f}"
    )

    col2.metric(
        "Unique Transactions",
        f"{total_transactions:,}"
    )

    col3.metric(
        "Quantity Sold",
        f"{total_quantity:,.0f}"
    )

    col4.metric(
        "Average Revenue per Transaction",
        f"${average_transaction_value:,.2f}"
    )

    st.divider()


    # ============================================================
    # 1. DAILY REVENUE TRENDS
    # ============================================================

    st.subheader("1. Daily Revenue Trends")

    st.write(
        "Shows how much revenue the business generates each day. "
        "Identify high-sales days and days when revenue decreases."
    )

    daily = (
        filtered.groupby("Date", as_index=False)
        .agg(
            Revenue=("Revenue per transaction", "sum")
        )
        .sort_values("Date")
    )

    daily["Date"] = pd.to_datetime(daily["Date"])

    daily_fig = px.line(
        daily,
        x="Date",
        y="Revenue",
        markers=True,
        title="Daily Revenue Trend",
        labels={
            "Date": "Transaction Date",
            "Revenue": "Revenue ($)"
        }
    )

    daily_fig.update_layout(
        hovermode="x unified"
    )

    st.plotly_chart(
        daily_fig,
        use_container_width=True
    )

    if not daily.empty:
        best_day = daily.loc[daily["Revenue"].idxmax()]
        lowest_day = daily.loc[daily["Revenue"].idxmin()]

        col1, col2 = st.columns(2)

        col1.info(
            f"Highest Revenue Day: {best_day['Date'].date()} "
            f"— ${best_day['Revenue']:,.2f}"
        )

        col2.info(
            f"Lowest Revenue Day: {lowest_day['Date'].date()} "
            f"— ${lowest_day['Revenue']:,.2f}"
        )


    # ============================================================
    # 2. WEEKLY REVENUE AND TRANSACTIONS
    # ============================================================

    st.subheader("2. Weekly Revenue and Transactions")

    st.write(
        "Weekly revenue is calculated by adding daily sales. "
        "Transactions are counted using unique transaction IDs."
    )

    weekly = (
        filtered.groupby("Week Start", as_index=False)
        .agg(
            Revenue=("Revenue per transaction", "sum"),
            Transactions=("transaction_id", "nunique"),
            Quantity=("transaction_qty", "sum")
        )
        .sort_values("Week Start")
    )

    col1, col2 = st.columns(2)

    with col1:
        weekly_revenue_fig = px.bar(
            weekly,
            x="Week Start",
            y="Revenue",
            title="Weekly Revenue",
            labels={
                "Week Start": "Week Starting",
                "Revenue": "Revenue ($)"
            }
        )

        st.plotly_chart(
            weekly_revenue_fig,
            use_container_width=True
        )

    with col2:
        weekly_transactions_fig = px.bar(
            weekly,
            x="Week Start",
            y="Transactions",
            title="Weekly Transactions",
            labels={
                "Week Start": "Week Starting",
                "Transactions": "Number of Transactions"
            }
        )

        st.plotly_chart(
            weekly_transactions_fig,
            use_container_width=True
        )

    with st.expander("View Weekly Summary Table"):
        st.dataframe(
            weekly.rename(
                columns={"Week Start": "Week Starting"}
            ),
            use_container_width=True,
            hide_index=True
        )


    # ============================================================
    # 3. UPWARD / DOWNWARD TREND ANALYSIS
    # ============================================================


    st.subheader("3. Upward / Downward Sales Patterns")

    st.write(
        "Compare monthly revenue to identify whether revenue "
        "is increasing or decreasing over time."
    )

    # Create monthly revenue data
    monthly = (
        df.groupby(df["Transaction_Date"].dt.to_period("M"))
        .agg(Revenue=("Revenue per transaction", "sum"))
        .reset_index()
    )

    # Convert monthly period into a date
    monthly["Month"] = monthly["Transaction_Date"].dt.to_timestamp()

    # Sort months chronologically
    monthly = monthly.sort_values("Month").reset_index(drop=True)


    if len(monthly) >= 2:

        # Calculate monthly revenue changes
        monthly["Revenue Change ($)"] = (
            monthly["Revenue"].diff()
        )

        monthly["Revenue Change (%)"] = (
            monthly["Revenue"].pct_change() * 100
        )

        first_revenue = monthly["Revenue"].iloc[0]
        last_revenue = monthly["Revenue"].iloc[-1]

        if first_revenue != 0:

            change_amount = last_revenue - first_revenue

            change_percent = (
                change_amount / abs(first_revenue)
            ) * 100

            if change_amount > 0:

                st.success(
                    f"Upward direction: Revenue in the last "
                    f"displayed month was ${change_amount:,.2f} "
                    f"({change_percent:.1f}%) higher than "
                    f"in the first displayed month."
                )

            elif change_amount < 0:

                st.warning(
                    f"Downward direction: Revenue in the last "
                    f"displayed month was "
                    f"${abs(change_amount):,.2f} lower "
                    f"({abs(change_percent):.1f}%) than "
                    f"in the first displayed month."
                )

            else:

                st.info(
                    "Revenue in the first and last months was equal."
                )

        else:

            st.info(
                "The first month's revenue is zero, so a percentage "
                "comparison cannot be calculated."
            )

        # Monthly Sales Trend Chart
        trend_fig = px.line(
            monthly,
            x="Month",
            y="Revenue",
            markers=True,
            title="Monthly Sales Trend Analysis",
            labels={
                "Month": "Month",
                "Revenue": "Revenue ($)"
            }
        )

        trend_fig.update_traces(
            texttemplate='$%{y:,.0f}',
            textposition='top center',
            mode='lines+markers+text',
            #line=dict(color=ORANGE)
        )

        trend_fig.update_layout(
            xaxis_title="Month",
            yaxis_title="Revenue ($)",
            template="plotly_white",
            xaxis=dict(
                tickformat="%b %Y"
            )
        )

        st.plotly_chart(
            trend_fig,
            use_container_width=True
        )

        # Monthly Revenue Change Table
        with st.expander("View Monthly Revenue Change Table"):

            display_monthly = monthly.copy()

            display_monthly["Month"] = (
                display_monthly["Month"].dt.strftime("%B %Y")
            )

            st.dataframe(
                display_monthly[
                    [
                        "Month",
                        "Revenue",
                        "Revenue Change ($)",
                        "Revenue Change (%)"
                    ]
                ],
                use_container_width=True,
                hide_index=True
            )

    else:

        st.info(
            "At least two months of data are needed "
            "to identify a revenue trend."
        )

    # ============================================================
    # 4. STORE-LEVEL TREND COMPARISON
    # ============================================================

    st.subheader("4. Store-Level Trend Comparison")

    st.write(
        "Compare weekly revenue for different store locations "
        "to identify which stores are performing better."
    )

    store_weekly = (
        filtered.groupby(
            ["Week Start", "store_location"],
            as_index=False
        )
        .agg(
            Revenue=("Revenue per transaction", "sum"),
            Transactions=("transaction_id", "nunique")
        )
        .sort_values("Week Start")
    )

    store_fig = px.line(
        store_weekly,
        x="Week Start",
        y="Revenue",
        color="store_location",
        markers=True,
        title="Weekly Revenue by Store",
        labels={
            "Week Start": "Week Starting",
            "Revenue": "Revenue ($)",
            "store_location": "Store Location"
        },
        hover_data=["Transactions"]
    )

    st.plotly_chart(
        store_fig,
        use_container_width=True
    )


    # ============================================================
    # STORE PERFORMANCE TABLE
    # ============================================================

    store_summary = (
        filtered.groupby(
            "store_location",
            as_index=False
        )
        .agg(
            Revenue=("Revenue per transaction", "sum"),
            Transactions=("transaction_id", "nunique"),
            Quantity=("transaction_qty", "sum")
        )
        .sort_values(
            "Revenue",
            ascending=False
        )
    )

    with st.expander("View Store Performance Summary"):
        st.dataframe(
            store_summary,
            use_container_width=True,
            hide_index=True
        )

    if not store_summary.empty:

        top_store = store_summary.iloc[0]

        st.info(
            f"Highest-revenue store: "
            f"{top_store['store_location']} — "
            f"${top_store['Revenue']:,.2f}"
        )


if page == "📅 Day-of-week Performance Charts":

    # ============================================================
    # PAGE 2 CONFIGURATION
    # ============================================================

    import streamlit as st
    st.set_page_config(
        page_title="Day-of-Week Performance Analysis",
        page_icon="📅",
        layout="wide",
    )

    WEEKDAY_ORDER = [
        "Monday", "Tuesday", "Wednesday", "Thursday",
        "Friday", "Saturday", "Sunday",
    ]

    st.title("📅 Day-of-Week Performance Analysis")

    st.info(
        "These are two different metrics: revenue measures money earned per day; "
        "transaction count measures how many distinct transactions occur per day."
    )


    @st.cache_data
    def load_and_prepare_data():
        data = pd.read_csv("C:/SEMESTER4/PROJECT2/CoffeeProjectData.csv")

        required_columns = [
            "Transaction_Date",
            "Revenue per transaction",
            "transaction_id",
            "store_location"
        ]
        missing = [col for col in required_columns if col not in data.columns]
        if missing:
            raise ValueError(
                "The CSV is missing required column(s): " + ", ".join(missing)
            )

        data["Transaction_Date"] = pd.to_datetime(
            data["Transaction_Date"], errors="coerce"
        )
        data["Revenue per transaction"] = pd.to_numeric(
            data["Revenue per transaction"], errors="coerce"
        )
        # data = data.dropna(subset=["Transaction_Date"]).copy()
        data = data.dropna(
                subset=[
                    "Transaction_Date",
                    "Revenue per transaction",
                    "transaction_id",
                    "store_location"
                ]
            ).copy()
        data["Date"] = data["Transaction_Date"].dt.normalize()
        data["Day of week"] = data["Date"].dt.day_name()
        return data
    data = load_and_prepare_data()
    # ============================================================
    # SIDEBAR FILTERS: Day-of-week Selector
    # ============================================================

    with st.sidebar:

        days_order = [
            "Monday", "Tuesday", "Wednesday",
            "Thursday", "Friday", "Saturday", "Sunday"
        ]

        day_of_week_selector = st.multiselect(
            "Day-of-week selector",
            options=days_order,
            default=days_order
        )

    # ============================================================
    # ---- Date filter ----
    min_date = data["Date"].min().date()
    max_date = data["Date"].max().date()

    st.sidebar.subheader("Filters")
    date_range = st.sidebar.date_input(
        "Transaction date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )

    if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
        start_date, end_date = date_range
    else:
        start_date = end_date = date_range

    filtered = data[
        data["Date"].between(
            pd.Timestamp(start_date),
            pd.Timestamp(end_date),
        )
    ].copy()
    # Apply Day-of-week selector
    filtered = filtered[
        filtered["Day of week"].isin(day_of_week_selector)
        ].copy()

    if filtered.empty:
        st.warning("No records are available in the selected date range.")
        st.stop()

    # ---- Correct daily-level aggregation ----
    # First, calculate totals for each calendar date. Then average those daily
    # values by weekday. This avoids treating every transaction row as a separate day.
    daily = (
        filtered.groupby(["Date", "Day of week"], as_index=False)
        .agg(
            Daily_Revenue=("Revenue per transaction", "sum"),
            Daily_Transactions=("transaction_id", "nunique"),
        )
    )

    # Include weekdays in Monday-to-Sunday order, even if a weekday is absent
    # from the selected date range.
    weekday_summary = (
        daily.groupby("Day of week")
        .agg(
            Unique_Dates=("Date", "nunique"),
            Total_Revenue=("Daily_Revenue", "sum"),
            Average_Revenue_Per_Day=("Daily_Revenue", "mean"),
            Total_Transactions=("Daily_Transactions", "sum"),
            Average_Transactions_Per_Day=("Daily_Transactions", "mean"),
        )
        .reindex(WEEKDAY_ORDER)
        .reset_index()
        .rename(columns={"Day of week": "Weekday"})
    )

    # Keep missing weekdays visible as missing rather than misleading zeroes.
    weekday_summary["Unique_Dates"] = (
        weekday_summary["Unique_Dates"].fillna(0).astype(int)
    )
    weekday_summary["Total_Transactions"] = (
        weekday_summary["Total_Transactions"].fillna(0).astype(int)
    )
    weekday_summary["Total_Revenue"] = weekday_summary["Total_Revenue"].fillna(0)

    # ---- KPI cards ----
    total_revenue = filtered["Revenue per transaction"].sum(min_count=1)
    transaction_count = filtered["transaction_id"].nunique()
    days_in_data = filtered["Date"].nunique()

    kpi1, kpi2, kpi3 = st.columns(3)
    kpi1.metric("Total Revenue in Selected Period", f"${total_revenue:,.2f}")
    kpi2.metric("Distinct Transactions", f"{transaction_count:,}")
    kpi3.metric("Calendar Dates with Data", f"{days_in_data:,}")

    st.divider()

    # ============================================================
    # 1. AVERAGE REVENUE BY WEEKDAY
    # ============================================================
    st.header("1. Average Revenue by Day of Week")
    st.write(
        "For each weekday, the app adds revenue across each date first, "
        "then calculates the average of those daily totals."
    )

    revenue_chart_data = weekday_summary.dropna(
        subset=["Average_Revenue_Per_Day"]
    )
    fig_revenue = px.bar(
        revenue_chart_data,
        x="Weekday",
        y="Average_Revenue_Per_Day",
        category_orders={"Weekday": WEEKDAY_ORDER},
        labels={
            "Weekday": "Day of Week",
            "Average_Revenue_Per_Day": "Average Daily Revenue ($)",
        },
        title="Average Daily Revenue by Weekday",
        text_auto=".2s",
        template="plotly_white",
    )
    fig_revenue.update_traces(
        marker_color="#F28E2B",
        hovertemplate="<b>%{x}</b><br>Average daily revenue: $%{y:,.2f}<extra></extra>",
    )
    fig_revenue.update_layout(
        xaxis_title="Day of Week",
        yaxis_title="Average Revenue per Day ($)",
        showlegend=False,
    )
    st.plotly_chart(fig_revenue, use_container_width=True)

    st.caption(
        "Formula: average revenue for a weekday = sum of that weekday's daily "
        "revenue totals ÷ number of unique dates for that weekday."
    )

    # ============================================================
    # 2. AVERAGE TRANSACTION COUNT BY WEEKDAY
    # ============================================================
    st.header("2. Average Transaction Count by Day")
    st.write(
        "For each calendar date, the app counts distinct transaction IDs. "
        "It then averages those daily counts for each weekday."
    )

    transaction_chart_data = weekday_summary.dropna(
        subset=["Average_Transactions_Per_Day"]
    )
    fig_transactions = px.bar(
        transaction_chart_data,
        x="Weekday",
        y="Average_Transactions_Per_Day",
        category_orders={"Weekday": WEEKDAY_ORDER},
        labels={
            "Weekday": "Day of Week",
            "Average_Transactions_Per_Day": "Average Transactions per Day",
        },
        title="Average Daily Transaction Count by Weekday",
        text_auto=".2f",
        template="plotly_white",
    )
    fig_transactions.update_traces(
        marker_color="#4E79A7",
        hovertemplate="<b>%{x}</b><br>Average transactions per day: %{y:,.2f}<extra></extra>",
    )
    fig_transactions.update_layout(
        xaxis_title="Day of Week",
        yaxis_title="Average Transactions per Day",
        showlegend=False,
    )
    st.plotly_chart(fig_transactions, use_container_width=True)

    st.caption(
        "Formula: average transactions for a weekday = sum of each matching "
        "date's distinct transaction count ÷ number of unique dates for that weekday."
    )

    # ============================================================
    # 3. WEEKDAY VS WEEKEND COMPARISON
    # ============================================================

    st.divider()
    st.header("3. Weekday vs Weekend Comparison")

    st.write(
        "Compare average daily revenue and average daily transactions "
        "between workdays (Monday–Friday) and weekends (Saturday–Sunday)."
    )

    # Classify each calendar date
    daily["Day_Type"] = daily["Date"].dt.dayofweek.apply(
        lambda day: "Weekend" if day >= 5 else "Weekday"
    )

    # Calculate daily averages for each group
    day_type_summary = (
        daily.groupby("Day_Type", as_index=False)
        .agg(
            Number_of_Days=("Date", "nunique"),
            Total_Revenue=("Daily_Revenue", "sum"),
            Average_Daily_Revenue=("Daily_Revenue", "mean"),
            Total_Transactions=("Daily_Transactions", "sum"),
            Average_Daily_Transactions=("Daily_Transactions", "mean"),
        )
    )

    # Keep weekday first and weekend second
    day_type_summary["Day_Type"] = pd.Categorical(
        day_type_summary["Day_Type"],
        categories=["Weekday", "Weekend"],
        ordered=True,
    )

    day_type_summary = day_type_summary.sort_values("Day_Type")

    # Revenue comparison chart
    st.subheader("Average Daily Revenue: Weekday vs Weekend")

    fig_day_revenue = px.bar(
        day_type_summary,
        x="Day_Type",
        y="Average_Daily_Revenue",
        text_auto=".2f",
        title="Average Daily Revenue Comparison",
        labels={
            "Day_Type": "Day Type",
            "Average_Daily_Revenue": "Average Daily Revenue ($)",
        },
        template="plotly_white",
    )

    fig_day_revenue.update_traces(
        marker_color="#F28E2B",
        textposition="outside",
        hovertemplate=(
            "<b>%{x}</b><br>"
            "Average daily revenue: $%{y:,.2f}<extra></extra>"
        ),
    )

    fig_day_revenue.update_layout(
        xaxis_title="Day Type",
        yaxis_title="Average Daily Revenue ($)",
        showlegend=False,
    )

    st.plotly_chart(fig_day_revenue, use_container_width=True)

    # Transaction comparison chart
    st.subheader("Average Daily Transactions: Weekday vs Weekend")

    fig_day_transactions = px.bar(
        day_type_summary,
        x="Day_Type",
        y="Average_Daily_Transactions",
        text_auto=".2f",
        title="Average Daily Transaction Comparison",
        labels={
            "Day_Type": "Day Type",
            "Average_Daily_Transactions": "Average Daily Transactions",
        },
        template="plotly_white",
    )

    fig_day_transactions.update_traces(
        marker_color="#F28E2B",
        textposition="outside",
        hovertemplate=(
            "<b>%{x}</b><br>"
            "Average daily transactions: %{y:,.2f}<extra></extra>"
        ),
    )

    fig_day_transactions.update_layout(
        xaxis_title="Day Type",
        yaxis_title="Average Daily Transactions",
        showlegend=False,
    )

    st.plotly_chart(fig_day_transactions, use_container_width=True)

    # Display comparison table
    st.subheader("Weekday vs Weekend Summary")

    comparison_table = day_type_summary.rename(
        columns={
            "Day_Type": "Day Type",
            "Number_of_Days": "Number of Dates",
            "Total_Revenue": "Total Revenue",
            "Average_Daily_Revenue": "Average Daily Revenue",
            "Total_Transactions": "Total Transactions",
            "Average_Daily_Transactions": "Average Daily Transactions",
        }
    ).copy()

    st.dataframe(
        comparison_table.style.format(
            {
                "Total Revenue": "${:,.2f}",
                "Average Daily Revenue": "${:,.2f}",
                "Average Daily Transactions": "{:,.2f}",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )

    # ============================================================
    # 4. BEHAVIORAL INTERPRETATION: WORKDAYS VS LEISURE DAYS
    # ============================================================

    st.divider()
    st.header("4. Behavioral Interpretation (Workdays vs Leisure Days)")

    weekday_row = day_type_summary[
        day_type_summary["Day_Type"] == "Weekday"
    ]

    weekend_row = day_type_summary[
        day_type_summary["Day_Type"] == "Weekend"
    ]

    if not weekday_row.empty and not weekend_row.empty:

        weekday_revenue = weekday_row["Average_Daily_Revenue"].iloc[0]
        weekend_revenue = weekend_row["Average_Daily_Revenue"].iloc[0]

        weekday_transactions = (
            weekday_row["Average_Daily_Transactions"].iloc[0]
        )
        weekend_transactions = (
            weekend_row["Average_Daily_Transactions"].iloc[0]
        )

        # Calculate percentage differences relative to weekdays
        revenue_change = (
            (weekend_revenue - weekday_revenue) / weekday_revenue * 100
            if weekday_revenue != 0 else None
        )

        transaction_change = (
            (weekend_transactions - weekday_transactions)
            / weekday_transactions * 100
            if weekday_transactions != 0 else None
        )

        # Revenue interpretation
        st.subheader("Revenue Behavior")

        if revenue_change is not None:
            if revenue_change > 0:
                st.success(
                    f"Weekend average daily revenue is {revenue_change:.2f}% "
                    "higher than weekday average daily revenue."
                )
                st.write(
                    "Possible interpretation: customers may spend more at the "
                    "coffee shop during weekends. Review product preferences, "
                    "customer traffic, and average spending to investigate why."
                )
            elif revenue_change < 0:
                st.info(
                    f"Weekday average daily revenue is {abs(revenue_change):.2f}% "
                    "higher than weekend average daily revenue."
                )
                st.write(
                    "Possible interpretation: weekday customers may contribute "
                    "more revenue, potentially due to regular coffee routines "
                    "or work-related visits."
                )
            else:
                st.info(
                    "Average daily revenue is equal on weekdays and weekends."
                )
        else:
            st.warning(
                "Revenue percentage comparison is unavailable because "
                "weekday average revenue is zero."
            )

        # Transaction interpretation
        st.subheader("Customer Activity Behavior")

        if transaction_change is not None:
            if transaction_change > 0:
                st.success(
                    f"Weekend average daily transactions are "
                    f"{transaction_change:.2f}% higher than weekdays."
                )
                st.write(
                    "Possible interpretation: the coffee shop may experience "
                    "more transaction activity on weekends. Consider reviewing "
                    "staffing levels and peak-hour demand."
                )
            elif transaction_change < 0:
                st.info(
                    f"Weekday average daily transactions are "
                    f"{abs(transaction_change):.2f}% higher than weekends."
                )
                st.write(
                    "Possible interpretation: weekday customer activity may be "
                    "stronger, potentially reflecting regular workday visits. "
                    "Consider staffing and inventory accordingly."
                )
            else:
                st.info(
                    "Average daily transaction counts are equal on weekdays "
                    "and weekends."
                )
        else:
            st.warning(
                "Transaction percentage comparison is unavailable because "
                "weekday average transactions are zero."
            )

        # Combined interpretation
        st.subheader("Business Recommendations")

        if (
            revenue_change is not None
            and transaction_change is not None
        ):
            if revenue_change > 0 and transaction_change > 0:
                st.write(
                    "- Weekends show higher average revenue and transaction "
                    "activity. Consider appropriate staffing and stock levels."
                )
            elif revenue_change > 0 and transaction_change < 0:
                st.write(
                    "- Weekends generate more revenue despite fewer transactions. "
                    "Investigate whether average spending per transaction is higher."
                )
            elif revenue_change < 0 and transaction_change > 0:
                st.write(
                    "- Weekends have more transactions but lower revenue. "
                    "Investigate average spending per transaction and product mix."
                )
            elif revenue_change < 0 and transaction_change < 0:
                st.write(
                    "- Weekdays perform better on both measures. Review weekday "
                    "customer patterns and explore ways to attract weekend customers."
                )
            else:
                st.write(
                    "- Revenue and transaction patterns differ between the two "
                    "periods. Review both metrics before making staffing or sales decisions."
                )

        st.caption(
            "These are data-based observations, not proof of customer motivation. "
            "Use customer surveys, product-level sales, and hourly transaction "
            "patterns to validate possible explanations."
        )

    else:
        st.warning(
            "Both weekdays and weekends must have dates in the selected period "
            "to generate the comparison and behavioral interpretation."
        )
        comparison_table = day_type_summary.rename(
            columns={
                "Day_Type": "Day Type",
                "Number_of_Days": "Number of Dates",
                "Total_Revenue": "Total Revenue",
                "Average_Daily_Revenue": "Average Daily Revenue",
                "Total_Transactions": "Total Transactions",
                "Average_Daily_Transactions": "Average Daily Transactions",
            }
        ).copy()


if page == "⏰ Hourly Demand Heatmaps":

    # ============================================================
    # PAGE 3 CONFIGURATION
    # ============================================================
    import streamlit as st

    st.set_page_config(
        page_title="Time-of-Day Demand Analysis",
        page_icon="⏰",
        layout="wide",
    )
    ORANGE = "#F28C28"
    # ============================================================
    # LOAD DATA
    # ============================================================

    @st.cache_data
    def load_data():

        df = pd.read_csv("C:/SEMESTER4/PROJECT2/CoffeeProjectData.csv")

        df.columns = df.columns.str.strip()

        # Check required columns
        required = [
            "transaction_qty",
            "unit_price",
            "Hour of day",
            "Time_Bucket",
            "Revenue per transaction"
        ]

        for col in required:
            if col not in df.columns:
                raise ValueError(f"Missing column: {col}")

        # Convert numeric columns
        # Use existing Revenue per transaction column
        df["Revenue"] = pd.to_numeric(
        df["Revenue per transaction"],
        errors="coerce"
    )
        df["transaction_qty"] = pd.to_numeric(
            df["transaction_qty"], errors="coerce"
        )

        df["unit_price"] = pd.to_numeric(
            df["unit_price"], errors="coerce"
        )

        df["Hour"] = pd.to_numeric(
            df["Hour of day"], errors="coerce"
        )

        # Calculate revenue
        df["Revenue"] = df["transaction_qty"] * df["unit_price"]

        # Remove invalid records
        df = df.dropna(
            subset=["Hour", "Revenue", "transaction_qty"]
        )

        df = df[df["Hour"].between(0, 23)].copy()

        df["Hour"] = df["Hour"].astype(int)

        # Create transaction ID if missing
        if "transaction_id" not in df.columns:
            df["transaction_id"] = range(1, len(df) + 1)

        return df


    df = load_data()


    # ============================================================
    # HELPER FUNCTION
    # ============================================================

    def period_name(hour):

        if 6 <= hour <= 10:
            return "Morning (6 AM–10 AM)"

        elif 11 <= hour <= 15:
            return "Midday (11 AM–3 PM)"

        elif 16 <= hour <= 20:
            return "Evening (4 PM–8 PM)"

        else:
            return "Other hours"


    # ============================================================
    # DASHBOARD TITLE
    # ============================================================

    st.title("⏰ Time-of-Day Demand Analysis")
    # ============================================================
    # SIDEBAR FILTER: Hour Range
    # ============================================================

    st.sidebar.header("Dashboard Filters")

    hour_range = st.sidebar.slider(
        "Hour Range",
        min_value=0,
        max_value=23,
        value=(0, 23)
    )
# Apply Hour Range Filter
    df = df[
    df["Hour"].between(hour_range[0], hour_range[1])
    ].copy()

    # Check empty data
    if df.empty:
        st.warning("No data available for this store selection.")
        st.stop()


    # ============================================================
    # HOURLY ANALYSIS
    # ============================================================

    hourly = (
        df.groupby("Hour")
        .agg(
            Transactions=("transaction_id", "nunique"),
            Revenue=("Revenue", "sum"),
            Units_Sold=("transaction_qty", "sum")
        )
        .reset_index()
    )

    # Display all hours from 6 AM to 8 PM if applicable
    if hourly["Hour"].min() >= 6 and hourly["Hour"].max() <= 20:

        all_hours = pd.DataFrame({
            "Hour": range(6, 21)
        })

        hourly = all_hours.merge(
            hourly,
            on="Hour",
            how="left"
        ).fillna(0)


    # Hour labels
    hourly["Hour Label"] = hourly["Hour"].apply(
        lambda h: (pd.Timestamp("2025-01-01") + pd.Timedelta(hours=int(h))).strftime("%I %p").lstrip("0")
    )
    hourly["Demand Period"] = hourly["Hour"].apply(period_name)

    peak_tx = hourly.loc[hourly["Transactions"].idxmax()]
    peak_rev = hourly.loc[hourly["Revenue"].idxmax()]
    slow_tx = hourly.loc[hourly["Transactions"].idxmin()]

    st.subheader("Overall Demand Summary")
    k1, k2, k3= st.columns(3)
    k1.metric("Highest Revenue Hour", peak_rev["Hour Label"], f"${peak_rev['Revenue']:,.2f}")
    k2.metric("Busiest Hour", peak_tx["Hour Label"], f"{int(peak_tx['Transactions']):,} transactions")
    k3.metric("Lowest Transaction Hour",slow_tx["Hour Label"], f"{int(slow_tx['Transactions']):,} transactions")

    st.divider()
    # ============================================================
    # 1. HOURLY TRANSACTION VOLUME
    # ============================================================
    st.subheader("1. Hourly Transaction Volume")
    st.caption("Shows how many transactions happen in each hour. Taller bars indicate more customer activity.")
    fig1 = px.bar(
        hourly, x="Hour Label", y="Transactions", text="Transactions",
        title="Number of Transactions by Hour",
        labels={"Hour Label": "Time of Day", "Transactions": "Number of Transactions"}
    )
    fig1.update_traces(marker_color=ORANGE, texttemplate="%{text:,.0f}", textposition="outside", cliponaxis=False)
    fig1.update_layout(showlegend=False, xaxis_title="Hour of Day", yaxis_title="Transactions")
    st.plotly_chart(fig1, use_container_width=True)

    # ============================================================
    # 2. HOURLY REVENUE DISTRIBUTION
    # ============================================================
    st.subheader("2. Hourly Revenue Distribution")
    st.caption("Shows the total sales revenue earned in each hour. Taller bars indicate more revenue.")
    fig2 = px.bar(
        hourly, x="Hour Label", y="Revenue", text="Revenue",
        title="Revenue Generated by Hour",
        labels={"Hour Label": "Time of Day", "Revenue": "Revenue"}
    )
    fig2.update_traces(marker_color=ORANGE, texttemplate="$%{text:,.0f}", textposition="outside", cliponaxis=False)
    fig2.update_layout(showlegend=False, xaxis_title="Hour of Day", yaxis_title="Revenue ($)")
    st.plotly_chart(fig2, use_container_width=True)

    st.divider()
    # ============================================================
    # 3. Morning Rush, Midday Slowdown and Evening Demand
    # ============================================================
    st.subheader("3. Morning Rush, Midday Slowdown and Evening Demand")

    period_order = [
        "Morning (6 AM–10 AM)", "Midday (11 AM–3 PM)",
        "Evening (4 PM–8 PM)", "Other hours"
    ]
    period_summary = (
        hourly.groupby("Demand Period", observed=False)
        .agg(Transactions=("Transactions", "sum"), Revenue=("Revenue", "sum"))
        .reindex(period_order, fill_value=0)
        .reset_index()
    )
    period_summary = period_summary.rename(columns={"index": "Demand Period"})

    fig3 = px.bar(
        period_summary, x="Demand Period", y="Transactions", text="Transactions",
        title="Transaction Volume: Morning vs Midday vs Evening",
        labels={"Demand Period": "Time Period", "Transactions": "Transactions"}
    )
    fig3.update_traces(marker_color=ORANGE, texttemplate="%{text:,.0f}", textposition="outside", cliponaxis=False)
    fig3.update_layout(showlegend=False, xaxis_title="", yaxis_title="Transactions")
    st.plotly_chart(fig3, use_container_width=True)

    fig4 = px.bar(
        period_summary, x="Demand Period", y="Revenue", text="Revenue",
        title="Revenue: Morning vs Midday vs Evening",
        labels={"Demand Period": "Time Period", "Revenue": "Revenue"}
    )
    fig4.update_traces(marker_color=ORANGE, texttemplate="$%{text:,.0f}", textposition="outside", cliponaxis=False)
    fig4.update_layout(showlegend=False, xaxis_title="", yaxis_title="Revenue ($)")
    st.plotly_chart(fig4, use_container_width=True)

    # ============================================================
    # 4. BUSINESS INSIGHTS
    # ============================================================
    st.subheader("4. Business Insights")
    period_values = period_summary.set_index("Demand Period")
    morning_tx = float(period_values.loc["Morning (6 AM–10 AM)", "Transactions"])
    midday_tx = float(period_values.loc["Midday (11 AM–3 PM)", "Transactions"])
    evening_tx = float(period_values.loc["Evening (4 PM–8 PM)", "Transactions"])

    a, b, c = st.columns(3)
    with a:
        st.markdown("**☀️ Morning rush**")
        st.metric("Transactions, 6 AM–10 AM", f"{morning_tx:,.0f}")
        st.write("Morning has the highest volume of the three periods." if morning_tx >= max(midday_tx, evening_tx) else "Morning is not the busiest of the three periods.")
    with b:
        st.markdown("**🌤️ Midday period**")
        st.metric("Transactions, 11 AM–3 PM", f"{midday_tx:,.0f}")
        st.write("Midday is the quietest period." if midday_tx <= min(morning_tx, evening_tx) else "Midday is not the quietest period.")
    with c:
        st.markdown("**🌆 Evening demand**")
        st.metric("Transactions, 4 PM–8 PM", f"{evening_tx:,.0f}")
        st.write("Evening demand is higher than midday." if evening_tx > midday_tx else "Evening demand is not higher than midday.")

    st.markdown("**Hourly observations**")
    st.write(f"- Busiest transaction hour: **{peak_tx['Hour Label']}** ({int(peak_tx['Transactions']):,} transactions).")
    st.write(f"- Highest revenue hour: **{peak_rev['Hour Label']}** (${peak_rev['Revenue']:,.2f}).")
    st.write(f"- Lowest transaction hour shown: **{slow_tx['Hour Label']}** ({int(slow_tx['Transactions']):,} transactions).")

    st.caption(
        "The time periods are defined as Morning 6–10 AM, Midday 11 AM–3 PM, "
        "and Evening 4–8 PM. Adjust these ranges if your business uses different hours."
    )

if page == "📍 Location Comparison Panels":

    # ============================================================
    # PAGE 4 CONFIGURATION
    # ============================================================
    import streamlit as st

    st.set_page_config(
        page_title="Cross-Location Temporal Comparison",
        page_icon="📍",
        layout="wide"
    )

    st.title("📍 Cross-Location Temporal Comparison")

    # ============================================================
    # LOAD DATA
    # ============================================================

    @st.cache_data
    def load_data():

        df = pd.read_csv(
            "C:/SEMESTER4/PROJECT2/CoffeeProjectData.csv"
        )

        required_columns = [
            "Transaction_Date",
            "transaction_id",
            "store_location",
            "transaction_qty",
            "Revenue per transaction",
            "Hour of day"
        ]

        missing = [
            col for col in required_columns
            if col not in df.columns
        ]

        if missing:
            raise ValueError(f"Missing columns: {missing}")

        df["Transaction_Date"] = pd.to_datetime(
            df["Transaction_Date"],
            errors="coerce"
        )

        df["Revenue per transaction"] = pd.to_numeric(
            df["Revenue per transaction"],
            errors="coerce"
        )

        df["transaction_qty"] = pd.to_numeric(
            df["transaction_qty"],
            errors="coerce"
        )

        df["Hour"] = pd.to_numeric(
            df["Hour of day"],
            errors="coerce"
        )

        # Extract day of week
        df["Day"] = df["Day of week"].astype("string")

        df = df.dropna(
            subset=[
                "Hour",
                "Day",
                "store_location",
                "transaction_id"
            ]
        ).copy()

        df["Hour"] = df["Hour"].astype(int)

        df = df[
            df["Hour"].between(0, 23)
        ]

        return df


    df = load_data()

    # ============================================================
    # SIDEBAR FILTERS: Revenue vs Quantity Toggle
    # ============================================================

    metric = st.sidebar.radio(
        "Revenue vs Quantity",
        ["Revenue", "Quantity"]
    )

    if metric == "Revenue":
        metric_column = "Revenue per transaction"
        metric_label = "Revenue ($)"
    else:
        metric_column = "transaction_qty"
        metric_label = "Quantity Sold"


    # ============================================================
    # HIDDEN ANALYSIS FILTERS (FOR OTHER FUNCTIONS)
    # ============================================================

    stores = sorted(df["store_location"].unique())

    selected_stores = stores

    days_order = [
        "Monday", "Tuesday", "Wednesday",
        "Thursday", "Friday", "Saturday", "Sunday"
    ]

    selected_days = days_order

    hour_range = (0, 23)


    # ============================================================
    # FILTER DATA
    # ============================================================

    filtered = df[
        df["store_location"].isin(selected_stores)
        & df["Day"].isin(selected_days)
        & df["Hour"].between(
            hour_range[0],
            hour_range[1]
        )
    ].copy()

    if filtered.empty:
        st.warning("No records found.")
        st.stop()


    # ============================================================
    # AGGREGATE METRIC
    # ============================================================

    def aggregate_metric(data, group_columns):

        return (
            data.groupby(group_columns)[metric_column]
            .sum()
            .reset_index(name="Value")
        )
    # ============================================================
    # 1. HOURLY HEATMAPS PER STORE
    # ============================================================

    st.header("1. Hourly Heatmaps per Store")

    st.write(
        "Compare customer activity across store locations "
        "and identify busy and quiet hours."
    )

    hourly = aggregate_metric(
        filtered,
        ["store_location", "Hour"]
    )

    heatmap_data = hourly.pivot(
        index="store_location",
        columns="Hour",
        values="Value"
    ).fillna(0)

    # Keep all selected hours in correct order
    heatmap_data = heatmap_data.reindex(
        columns=range(hour_range[0], hour_range[1] + 1),
        fill_value=0
    )

    fig = px.imshow(
        heatmap_data,
        labels={
            "x": "Hour of Day",
            "y": "Store Location",
            "color": metric_label
        },
        x=[f"{h:02d}:00" for h in heatmap_data.columns],
        y=heatmap_data.index,
        color_continuous_scale="Oranges",
        aspect="auto",
        title=f"Hourly {metric} Heatmap by Store"
    )

    fig.update_layout(
        height=450
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.caption(
        "Darker cells represent higher activity; "
        "lighter cells represent lower activity."
    )


    # ============================================================
    # 2. PEAK-HOUR ALIGNMENT OR DIVERGENCE
    # ============================================================

    st.header("2. Peak-Hour Alignment or Divergence")

    st.write(
        "Identify the busiest hour for each store and "
        "check whether different locations share the same peak time."
    )

    peak_hours = (
        hourly.sort_values(
            ["store_location", "Value"],
            ascending=[True, False]
        )
        .groupby("store_location")
        .first()
        .reset_index()
    )

    peak_hours["Peak Time"] = peak_hours["Hour"].apply(
        lambda h: f"{int(h):02d}:00"
    )

    peak_fig = px.bar(
        peak_hours,
        x="store_location",
        y="Value",
        color="store_location",
        text="Peak Time",
        title=f"Peak-Hour {metric} by Store",
        labels={
            "store_location": "Store Location",
            "Value": metric_label
        }
    )

    peak_fig.update_traces(
        textposition="outside"
    )

    st.plotly_chart(
        peak_fig,
        use_container_width=True
    )

    st.subheader("Peak-Hour Summary")

    st.dataframe(
        peak_hours[
            [
                "store_location",
                "Peak Time",
                "Value"
            ]
        ].rename(
            columns={
                "store_location": "Store Location",
                "Peak Time": "Busiest Hour",
                "Value": metric_label
            }
        ),
        use_container_width=True,
        hide_index=True
    )

    if len(peak_hours) > 0:

        unique_peaks = peak_hours["Hour"].nunique()

        if unique_peaks == 1:

            st.success(
                "Peak-hour alignment: All selected stores "
                "have the same busiest hour."
            )

        else:

            st.info(
                "Peak-hour divergence: Selected stores "
                "experience their busiest activity at different hours."
            )


    # ============================================================
    # 3. LOCATION-SPECIFIC CUSTOMER BEHAVIOUR
    # ============================================================

    st.header("3. Location-Specific Customer Behaviour Insights")

    st.write(
        "Understand how customer activity differs between "
        "locations throughout the day."
    )

    # Hourly activity comparison
    location_hourly = hourly.copy()

    location_fig = px.line(
        location_hourly,
        x="Hour",
        y="Value",
        color="store_location",
        markers=True,
        title=f"Hourly {metric} Comparison Across Locations",
        labels={
            "Hour": "Hour of Day",
            "Value": metric_label,
            "store_location": "Store Location"
        }
    )

    location_fig.update_xaxes(
        tickmode="linear",
        dtick=1
    )

    st.plotly_chart(
        location_fig,
        use_container_width=True
    )


    # ============================================================
    # LOCATION PERFORMANCE SUMMARY
    # ============================================================

    st.subheader("Location Performance Summary")

    location_summary = aggregate_metric(
        filtered,
        ["store_location"]
    )

    location_summary = location_summary.sort_values(
        "Value",
        ascending=False
    )

    st.dataframe(
        location_summary.rename(
            columns={
                "store_location": "Store Location",
                "Value": metric_label
            }
        ),
        use_container_width=True,
        hide_index=True
    )


    # ============================================================
    # AUTOMATED INSIGHTS
    # ============================================================

    st.subheader("Business Insights")

    for _, row in peak_hours.iterrows():

        store = row["store_location"]
        peak = int(row["Hour"])

        store_data = hourly[
            hourly["store_location"] == store
        ]

        quiet = store_data.loc[
            store_data["Value"].idxmin()
        ]

        st.info(
            f"**{store}:** Its highest {metric.lower()} "
            f"occurs at {peak:02d}:00. "
            f"Its lowest activity occurs at "
            f"{int(quiet['Hour']):02d}:00."
        )


    st.markdown("---")

    st.caption(
        "Analysis is based on the selected dates, stores, "
        "weekdays, hours, and comparison metric. "
        "Observed patterns describe the dataset and do not "
        "by themselves establish the reasons for customer behaviour."
    )
