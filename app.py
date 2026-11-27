
import streamlit as st
import sqlite3
import pandas as pd

# 1. Page configuration
st.set_page_config(
    page_title="Personal Expense Tracker",
    page_icon="💰",
    layout="wide"
)

# 2. Connect to the database
conn = sqlite3.connect("expenses.db")
cursor = conn.cursor()

# 3. Create the expenses table
cursor.execute("""
    CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT,
        category TEXT,
        amount REAL,
        description TEXT
    )
""")

conn.commit()
# Create the budget settings table

cursor.execute("""
    CREATE TABLE IF NOT EXISTS budget_settings (
        id INTEGER PRIMARY KEY,
        monthly_budget REAL
    )
""")

# Set a default budget if one doesn't exist

cursor.execute("""
    INSERT OR IGNORE INTO budget_settings (id, monthly_budget)
    VALUES (1, 10000)
""")

conn.commit()

# 4. Dashboard heading
st.title("💰 Personal Expense Tracker")
st.write("Track and manage your daily expenses.")

st.divider()

# 5. Add expense form
st.subheader("Add a New Expense")

with st.form("expense_form"):

    date = st.date_input("Date")

    category = st.selectbox(
        "Category",
        ["Food", "Travel", "Shopping", "Bills",
         "Entertainment", "Health", "Other"]
    )

    amount = st.number_input(
        "Amount (₹)",
        min_value=0.0,
        step=10.0
    )

    description = st.text_input("Description").strip()

    submitted = st.form_submit_button("Add Expense")

    if submitted:
        if amount <= 0:
            st.error("Please enter an amount greater than zero.")

        elif not description:
            st.error("Please enter a description.")

        else:
            cursor.execute("""
                INSERT INTO expenses
                (date, category, amount, description)
                VALUES (?, ?, ?, ?)
            """, (str(date), category, amount, description))

            conn.commit()

            st.success("Expense saved successfully!")

# 6. Display saved expenses
# Monthly Budget

st.divider()
st.subheader("Monthly Budget")

# Load saved monthly budget

cursor.execute(
    "SELECT monthly_budget FROM budget_settings WHERE id = 1"
)

saved_budget = cursor.fetchone()[0]

with st.form("budget_form"):

    monthly_budget = st.number_input(
        "Set Your Monthly Budget (₹)",
        min_value=0.0,
        value=float(saved_budget),
        step=500.0
    )

    save_budget = st.form_submit_button("Save Budget")

    if save_budget:

        cursor.execute(
            "UPDATE budget_settings SET monthly_budget = ? WHERE id = 1",
            (monthly_budget,)
        )

        conn.commit()

        st.success("Monthly budget saved successfully!")
        st.rerun()

# Save updated budget

if monthly_budget != saved_budget:

    cursor.execute(
        "UPDATE budget_settings SET monthly_budget = ? WHERE id = 1",
        (monthly_budget,)
    )

    conn.commit()

    st.success("Monthly budget saved successfully!")


st.divider()
st.subheader("Your Transactions")

df = pd.read_sql_query(
    "SELECT * FROM expenses ORDER BY date DESC, id DESC",
    conn
)
df["date"] = pd.to_datetime(df["date"])
# Calculate current month's spending

current_month = pd.Timestamp.today().strftime("%Y-%m")

current_month_expenses = df[
    df["date"].dt.strftime("%Y-%m") == current_month
]["amount"].sum()

remaining_budget = monthly_budget - current_month_expenses

budget_percentage = (
    current_month_expenses / monthly_budget * 100
    if monthly_budget > 0 else 0
)

st.metric(
    "Spent This Month",
    f"₹{current_month_expenses:,.2f}"
)

st.metric(
    "Remaining Budget",
    f"₹{remaining_budget:,.2f}"
)

st.progress(min(budget_percentage / 100, 1.0))

st.write(f"Budget used: {budget_percentage:.1f}%")

# Budget alerts

if budget_percentage >= 100:

    st.error("🚨 Budget exceeded! You have crossed your monthly limit.")

elif budget_percentage >= 90:

    st.warning("⚠️ Alert! You have used 90% or more of your budget.")

elif budget_percentage >= 75:

    st.warning("⚠️ Caution! You have used 75% of your budget.")

else:

    st.success("✅ You're managing your budget well!")

# Date range filter

st.subheader("Filter Expenses by Date")

if not df.empty:

    df["date"] = pd.to_datetime(df["date"])

    min_date = df["date"].min().date()
    max_date = df["date"].max().date()

    # Reset function
    def reset_dates():
        st.session_state["start_date"] = min_date
        st.session_state["end_date"] = max_date

    # Initialize date values
    if "start_date" not in st.session_state:
        st.session_state["start_date"] = min_date

    if "end_date" not in st.session_state:
        st.session_state["end_date"] = max_date

    col1, col2, col3 = st.columns([2, 2, 1])

    with col1:
        start_date = st.date_input(
            "Start Date",
            key="start_date"
        )

    with col2:
        end_date = st.date_input(
            "End Date",
            key="end_date"
        )

    with col3:
        st.write("")
        st.write("")
        st.button(
            "Reset Filter",
            on_click=reset_dates
        )

    filtered_df = df[
        (df["date"].dt.date >= start_date) &
        (df["date"].dt.date <= end_date)
    ]

    st.write("Filtered Transactions")
    st.dataframe(filtered_df, use_container_width=True)

    filtered_total = filtered_df["amount"].sum()

    st.metric(
        "Expenses in Selected Period",
        f"₹{filtered_total:,.2f}"
    )

else:
    st.info("Add expenses to use date filters.")


if not df.empty:

    
    search_term = st.text_input("Search Transactions")

    filtered_transactions = df[
        df.astype(str).apply(
            lambda row: row.str.contains(
                search_term, case=False
            ).any(),
            axis=1
        )
    ]

    categories = sorted(
    filtered_transactions["category"].dropna().unique().tolist()
)

    selected_category = st.selectbox(
    "Filter by Category",
    ["All Categories"] + categories,
    key="transaction_category_filter"
)
    if selected_category != "All Categories":
     filtered_transactions = filtered_transactions[
        filtered_transactions["category"] == selected_category
    ]

       
    sort_choice = st.selectbox(
        "Sort Transactions By",
        ["Date", "Amount"]
    )

    sort_order = st.radio(
        "Sort Order",
        ["Newest / Highest First", "Oldest / Lowest First"],
        horizontal=True
    )

    sort_column = "date" if sort_choice == "Date" else "amount"

    sorted_transactions = filtered_transactions.sort_values(
        by=sort_column,
        ascending=(sort_order == "Oldest / Lowest First")
    )

    st.dataframe(sorted_transactions, use_container_width=True)
        # Category-wise spending summary
    st.subheader("Category-wise Spending Summary")

    category_summary = filtered_transactions.groupby("category")["amount"].sum().reset_index()

    category_summary["Percentage"] = (
        category_summary["amount"] / category_summary["amount"].sum() * 100
    )

    category_summary["Percentage"] = category_summary["Percentage"].round(2)

    st.dataframe(category_summary, use_container_width=True)
    
    
    
        # Export expenses to CSV
    st.subheader("Export Your Expenses")

    csv_data = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Expenses as CSV",
        data=csv_data,
        file_name="my_expenses.csv",
        mime="text/csv"
    )

    total = df["amount"].sum()
    average_expense = df["amount"].mean()
    highest_expense = df["amount"].max()

    

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Transactions", len(df))

    with col2:
        average_expense = df["amount"].mean()
        st.metric("Average Expense", f"₹{average_expense:,.2f}")

    with col3:
        highest_expense = df["amount"].max()
        st.metric("Highest Expense", f"₹{highest_expense:,.2f}")
        # Category-wise spending chart
    st.subheader("Spending by Category")

    category_totals = df.groupby("category")["amount"].sum()
    top_category = category_totals.idxmax()
    top_category_amount = category_totals.max()

    st.metric(
    "Top Spending Category",
    top_category,
    f"₹{top_category_amount:,.2f}"
)

    st.bar_chart(category_totals)
    st.subheader("Top 5 Highest Expenses")

    top_expenses = df.nlargest(5, "amount")

    st.dataframe(
    top_expenses[["date", "category", "amount", "description"]],
    use_container_width=True,
    hide_index=True
) 
        # Monthly expense analysis

    st.divider()
    st.subheader("Monthly Expense Analysis")

    df["date"] = pd.to_datetime(df["date"])

    df["month"] = df["date"].dt.strftime("%B %Y")

    monthly_totals = df.groupby("month")["amount"].sum()

    st.bar_chart(monthly_totals)
        # Monthly spending trend
    st.subheader("Monthly Spending Trend")

    monthly_trend = df.copy()

    monthly_trend["month"] = (
        pd.to_datetime(monthly_trend["date"])
        .dt.to_period("M")
        .astype(str)
    )

    monthly_trend = (
        monthly_trend.groupby("month")["amount"]
        .sum()
        .sort_index()
    )

    st.line_chart(monthly_trend)

else:
    st.info("No expenses recorded yet.")


# 7. Edit an expense
st.divider()
st.subheader("Edit an Expense")

if not df.empty:

    edit_expense_options = df["id"].tolist()

    edit_expense_id = st.selectbox(
        "Select Expense to Edit",
        edit_expense_options,
        key="edit_expense_selectbox",
        format_func=lambda x: (
            f"ID {x} | "
            f"{df.loc[df['id'] == x, 'category'].iloc[0]} | "
            f"₹{df.loc[df['id'] == x, 'amount'].iloc[0]:,.2f} | "
            f"{df.loc[df['id'] == x, 'date'].iloc[0]}"
        )
    )

    selected_expense = df[df["id"] == edit_expense_id].iloc[0]

    with st.form("edit_expense_form"):

        edit_date = st.date_input(
            "Date",
            value=pd.to_datetime(selected_expense["date"]).date(),
            key="edit_date"
        )

        edit_categories = sorted(
            df["category"].dropna().unique().tolist()
        )

        edit_category = st.selectbox(
            "Category",
            edit_categories,
            index=edit_categories.index(selected_expense["category"]),
            key="edit_category"
        )

        edit_amount = st.number_input(
            "Amount (₹)",
            min_value=0.01,
            value=float(selected_expense["amount"]),
            key="edit_amount"
        )

        edit_description = st.text_input(
            "Description",
            value=str(selected_expense["description"]),
            key="edit_description"
        )

        update_submitted = st.form_submit_button("Update Expense")

    if update_submitted:

        if edit_amount <= 0:
            st.error("Please enter an amount greater than zero.")

        elif not edit_description.strip():
            st.error("Please enter a description.")

        else:
            cursor.execute(
                """
                UPDATE expenses
                SET date = ?, category = ?, amount = ?, description = ?
                WHERE id = ?
                """,
                (
                    str(edit_date),
                    edit_category,
                    edit_amount,
                    edit_description.strip(),
                    edit_expense_id
                )
            )

            conn.commit()
            st.success("Expense updated successfully!")
            st.rerun()

else:
    st.info("No expenses available to edit.")


# 7. Delete an expense
st.divider()

st.subheader("Delete an Expense")

if not df.empty:

    expense_options = df["id"].tolist()

    expense_id = st.selectbox(
        "Select Expense to Delete",
        expense_options,
        key="delete_expense_selectbox",
        format_func=lambda x: (
            f"ID {x} | "
            f"{df.loc[df['id'] == x, 'category'].iloc[0]} | "
            f"₹{df.loc[df['id'] == x, 'amount'].iloc[0]:,.2f} | "
            f"{df.loc[df['id'] == x, 'date'].iloc[0]}"
        )
    )

    if st.button("Delete Selected Expense", key="delete_selected_expense_btn"):
        st.session_state["confirm_delete"] = True

    if st.session_state.get("confirm_delete", False):
        st.warning("Are you sure you want to delete this expense?")

        col1, col2 = st.columns(2)

        with col1:
            if st.button("Yes, Delete", key="confirm_delete_btn"):
                cursor.execute(
                    "DELETE FROM expenses WHERE id = ?",
                    (expense_id,)
                )
                conn.commit()
                st.session_state["confirm_delete"] = False
                st.session_state["delete_success"] = True
                st.rerun()

        with col2:
            if st.button("Cancel", key="cancel_delete_btn"):
                st.session_state["confirm_delete"] = False
                st.rerun()

else:
    st.info("No expenses available to delete.")
if st.session_state.get("delete_success", False):
    st.success("Expense deleted successfully!")
    st.session_state["delete_success"] = False
# 8. Close database connection
conn.close()

