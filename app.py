"""
Personal Expense Tracker
A session-based Streamlit portfolio demo.

Features:
- Fictional sample expenses for each visitor session
- Add, edit, and delete transactions
- Monthly budget and spending alerts
- Search, date/category filters, and sorting
- Spending summaries and charts
- CSV export

Privacy note:
This demo uses Streamlit session state only. It does not store visitor
transactions in a shared database or guarantee persistence after a session ends.
Do not enter real or sensitive financial information.
"""

from datetime import date, timedelta
from io import BytesIO

import pandas as pd
import streamlit as st


# -------------------------------------------------------------------
# Page configuration and constants
# -------------------------------------------------------------------

st.set_page_config(
    page_title="Personal Expense Tracker",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded",
)

APP_TITLE = "Personal Expense Tracker"
CURRENCY = "₹"
DEFAULT_BUDGET = 10_000.0

CATEGORIES = [
    "Food",
    "Travel",
    "Shopping",
    "Bills",
    "Entertainment",
    "Health",
    "Education",
    "Other",
]

DATA_COLUMNS = ["id", "date", "category", "amount", "description"]


# -------------------------------------------------------------------
# Session data
# -------------------------------------------------------------------

def create_sample_expenses() -> pd.DataFrame:
    """Create fictional transactions relative to today's date."""
    today = date.today()
    rows = [
        (1, today - timedelta(days=1), "Food", 280.00, "Lunch at a cafe"),
        (2, today - timedelta(days=2), "Travel", 120.00, "Metro and bus fare"),
        (3, today - timedelta(days=4), "Shopping", 850.00, "Everyday essentials"),
        (4, today - timedelta(days=7), "Bills", 499.00, "Mobile recharge"),
        (5, today - timedelta(days=10), "Entertainment", 350.00, "Movie ticket"),
        (6, today - timedelta(days=13), "Food", 190.00, "Breakfast"),
        (7, today - timedelta(days=18), "Health", 420.00, "Pharmacy purchase"),
        (8, today - timedelta(days=25), "Travel", 260.00, "Cab ride"),
        (9, today - timedelta(days=32), "Food", 540.00, "Dinner with friends"),
        (10, today - timedelta(days=39), "Other", 300.00, "Miscellaneous expense"),
        (11, today - timedelta(days=46), "Education", 650.00, "Online learning resource"),
        (12, today - timedelta(days=53), "Bills", 799.00, "Internet bill"),
    ]
    return pd.DataFrame(rows, columns=DATA_COLUMNS)


def initialise_session() -> None:
    """Initialise visitor-specific demo data once per Streamlit session."""
    if "expenses" not in st.session_state:
        st.session_state.expenses = create_sample_expenses()

    if "monthly_budget" not in st.session_state:
        st.session_state.monthly_budget = DEFAULT_BUDGET

    if "next_expense_id" not in st.session_state:
        existing_ids = st.session_state.expenses["id"]
        st.session_state.next_expense_id = (
            int(existing_ids.max()) + 1 if not existing_ids.empty else 1
        )

    if "confirm_delete_id" not in st.session_state:
        st.session_state.confirm_delete_id = None


def get_expenses() -> pd.DataFrame:
    """Return a safe working copy with dates converted to pandas timestamps."""
    frame = st.session_state.expenses.copy()
    if not frame.empty:
        frame["date"] = pd.to_datetime(frame["date"])
        frame["amount"] = pd.to_numeric(frame["amount"], errors="coerce").fillna(0.0)
    return frame


def money(value: float) -> str:
    """Format a number as Indian rupees."""
    return f"{CURRENCY}{value:,.2f}"


initialise_session()


# -------------------------------------------------------------------
# Header
# -------------------------------------------------------------------

st.title("💰 Personal Expense Tracker")
st.markdown(
    "Track spending, manage a monthly budget, and explore your expenses "
    "through an interactive dashboard."
)

with st.expander("About this portfolio demo and your data", expanded=False):
    st.info(
        "This is a public portfolio demonstration. It starts with fictional "
        "sample expenses and keeps changes in your current Streamlit session. "
        "There is no shared visitor database, and changes are not guaranteed "
        "to remain after the session ends. Please do not enter real or sensitive "
        "financial information."
    )

st.divider()


# -------------------------------------------------------------------
# Sidebar: budget and quick guidance
# -------------------------------------------------------------------

with st.sidebar:
    st.header("⚙️ Demo settings")
    st.caption("Your changes apply only to this browser session.")

    with st.form("sidebar_budget_form"):
        budget_input = st.number_input(
            "Monthly budget",
            min_value=0.0,
            value=float(st.session_state.monthly_budget),
            step=500.0,
            format="%.2f",
        )
        budget_saved = st.form_submit_button(
            "Update budget",
            use_container_width=True,
        )

    if budget_saved:
        st.session_state.monthly_budget = float(budget_input)
        st.success("Budget updated for this session.")
        st.rerun()

    st.divider()
    st.markdown("**Quick guide**")
    st.caption("1. Add a transaction.")
    st.caption("2. Set your monthly budget.")
    st.caption("3. Filter and analyse spending.")
    st.caption("4. Edit, delete, or export transactions.")

    if st.button("Reset demo data", use_container_width=True):
        st.session_state.expenses = create_sample_expenses()
        st.session_state.monthly_budget = DEFAULT_BUDGET
        st.session_state.next_expense_id = int(
            st.session_state.expenses["id"].max()
        ) + 1
        st.session_state.confirm_delete_id = None
        st.success("Demo data has been reset.")
        st.rerun()


# -------------------------------------------------------------------
# Add transaction
# -------------------------------------------------------------------

st.header("➕ Add a new expense")

with st.form("add_expense_form", clear_on_submit=True):
    add_date_col, add_category_col = st.columns(2)

    with add_date_col:
        expense_date = st.date_input("Expense date", value=date.today())

    with add_category_col:
        expense_category = st.selectbox("Category", CATEGORIES)

    add_amount_col, add_description_col = st.columns(2)

    with add_amount_col:
        expense_amount = st.number_input(
            "Amount (₹)",
            min_value=0.0,
            value=0.0,
            step=10.0,
            format="%.2f",
        )

    with add_description_col:
        expense_description = st.text_input(
            "Description",
            placeholder="e.g. Groceries, cab fare, electricity bill",
            max_chars=120,
        )

    add_submitted = st.form_submit_button(
        "Add expense",
        type="primary",
        use_container_width=True,
    )

if add_submitted:
    if expense_amount <= 0:
        st.error("Enter an amount greater than ₹0.")
    elif not expense_description.strip():
        st.error("Please enter a short description.")
    else:
        new_expense = {
            "id": int(st.session_state.next_expense_id),
            "date": expense_date,
            "category": expense_category,
            "amount": float(expense_amount),
            "description": expense_description.strip(),
        }
        st.session_state.expenses = pd.concat(
            [
                st.session_state.expenses,
                pd.DataFrame([new_expense]),
            ],
            ignore_index=True,
        )
        st.session_state.next_expense_id += 1
        st.success("Expense added.")
        st.rerun()


# Refresh after a possible form submission.
expenses_df = get_expenses()
today = date.today()
current_month_key = today.strftime("%Y-%m")

if not expenses_df.empty:
    current_month_mask = expenses_df["date"].dt.strftime("%Y-%m") == current_month_key
    current_month_spend = float(expenses_df.loc[current_month_mask, "amount"].sum())
else:
    current_month_spend = 0.0

monthly_budget_value = float(st.session_state.monthly_budget)
remaining_budget = monthly_budget_value - current_month_spend
budget_used = (
    current_month_spend / monthly_budget_value * 100
    if monthly_budget_value > 0
    else 0.0
)


# -------------------------------------------------------------------
# Overview and budget status
# -------------------------------------------------------------------

st.divider()
st.header("📊 Financial overview")

if expenses_df.empty:
    total_spend = 0.0
    transaction_count = 0
    average_spend = 0.0
    highest_spend = 0.0
else:
    total_spend = float(expenses_df["amount"].sum())
    transaction_count = int(len(expenses_df))
    average_spend = float(expenses_df["amount"].mean())
    highest_spend = float(expenses_df["amount"].max())

overview_cols = st.columns(4)
overview_cols[0].metric("Total expenses", money(total_spend))
overview_cols[1].metric("Transactions", f"{transaction_count}")
overview_cols[2].metric("Average expense", money(average_spend))
overview_cols[3].metric("Highest expense", money(highest_spend))

st.subheader("Monthly budget")

budget_cols = st.columns(3)
budget_cols[0].metric("Spent this month", money(current_month_spend))
budget_cols[1].metric("Monthly budget", money(monthly_budget_value))
budget_cols[2].metric(
    "Budget remaining",
    money(remaining_budget),
    delta=(
        f"{money(abs(remaining_budget))} over budget"
        if remaining_budget < 0
        else "Available"
    ),
    delta_color="inverse" if remaining_budget < 0 else "normal",
)

if monthly_budget_value > 0:
    st.progress(min(max(budget_used / 100, 0.0), 1.0))
    st.caption(f"{budget_used:.1f}% of your monthly budget used.")
    if budget_used >= 100:
        st.error("🚨 You have exceeded your monthly budget.")
    elif budget_used >= 90:
        st.warning("⚠️ You have used at least 90% of your monthly budget.")
    elif budget_used >= 75:
        st.warning("⚠️ You have used at least 75% of your monthly budget.")
    else:
        st.success("You're within your monthly budget.")
else:
    st.warning("Your monthly budget is set to ₹0. Set a budget to see progress.")


# -------------------------------------------------------------------
# Transaction search, filtering, sorting and export
# -------------------------------------------------------------------

st.divider()
st.header("🧾 Transactions")

if expenses_df.empty:
    st.info("There are no transactions yet. Add an expense above to get started.")
    filtered_df = expenses_df.copy()
else:
    min_expense_date = expenses_df["date"].min().date()
    max_expense_date = expenses_df["date"].max().date()

    filter_col1, filter_col2 = st.columns(2)
    with filter_col1:
        start_date = st.date_input(
            "From date",
            value=min_expense_date,
            min_value=min_expense_date,
            max_value=max_expense_date,
            key="filter_start_date",
        )
    with filter_col2:
        end_date = st.date_input(
            "To date",
            value=max_expense_date,
            min_value=min_expense_date,
            max_value=max_expense_date,
            key="filter_end_date",
        )

    search_col, category_col = st.columns(2)
    with search_col:
        search_query = st.text_input(
            "Search description or category",
            placeholder="Type to search...",
        )
    with category_col:
        category_options = ["All categories"] + sorted(
            expenses_df["category"].dropna().unique().tolist()
        )
        selected_category = st.selectbox(
            "Category filter",
            category_options,
            key="transaction_category_filter",
        )

    if start_date > end_date:
        st.warning("The start date must be on or before the end date.")
        filtered_df = expenses_df.iloc[0:0].copy()
    else:
        filtered_df = expenses_df[
            expenses_df["date"].dt.date.between(start_date, end_date)
        ].copy()

    if search_query.strip():
        searchable = (
            filtered_df["description"].fillna("").astype(str)
            + " "
            + filtered_df["category"].fillna("").astype(str)
        )
        filtered_df = filtered_df[
            searchable.str.contains(search_query.strip(), case=False, na=False)
        ]

    if selected_category != "All categories":
        filtered_df = filtered_df[
            filtered_df["category"] == selected_category
        ]

    sort_col1, sort_col2 = st.columns(2)
    with sort_col1:
        sort_by = st.selectbox("Sort by", ["Date", "Amount"], key="sort_by")
    with sort_col2:
        sort_direction = st.radio(
            "Order",
            ["Newest / highest first", "Oldest / lowest first"],
            horizontal=True,
            key="sort_direction",
        )

    sort_field = "date" if sort_by == "Date" else "amount"
    filtered_df = filtered_df.sort_values(
        by=sort_field,
        ascending=(sort_direction == "Oldest / lowest first"),
    )

    st.caption(f"Showing {len(filtered_df)} of {len(expenses_df)} transactions.")
    display_df = filtered_df.copy()
    if not display_df.empty:
        display_df["date"] = display_df["date"].dt.strftime("%d %b %Y")
        display_df["amount"] = display_df["amount"].map(money)

    st.dataframe(
        display_df[DATA_COLUMNS] if not display_df.empty else display_df,
        use_container_width=True,
        hide_index=True,
    )

    selected_period_total = (
        float(filtered_df["amount"].sum()) if not filtered_df.empty else 0.0
    )
    st.metric("Total for current filters", money(selected_period_total))

    export_col1, export_col2 = st.columns(2)
    with export_col1:
        all_csv = expenses_df.copy()
        all_csv["date"] = all_csv["date"].dt.strftime("%Y-%m-%d")
        st.download_button(
            "Download all transactions (CSV)",
            data=all_csv.to_csv(index=False).encode("utf-8"),
            file_name="expense_tracker_all_transactions.csv",
            mime="text/csv",
            use_container_width=True,
        )

    with export_col2:
        filtered_csv = filtered_df.copy()
        if not filtered_csv.empty:
            filtered_csv["date"] = filtered_csv["date"].dt.strftime("%Y-%m-%d")
        st.download_button(
            "Download filtered transactions (CSV)",
            data=filtered_csv.to_csv(index=False).encode("utf-8"),
            file_name="expense_tracker_filtered_transactions.csv",
            mime="text/csv",
            use_container_width=True,
            disabled=filtered_csv.empty,
        )


# -------------------------------------------------------------------
# Spending analysis and charts
# -------------------------------------------------------------------

st.divider()
st.header("📈 Spending analysis")

if expenses_df.empty:
    st.info("Add a few expenses to see spending analysis and charts.")
else:
    chart_col1, chart_col2 = st.columns(2)

    category_totals = (
        expenses_df.groupby("category")["amount"]
        .sum()
        .sort_values(ascending=False)
    )

    with chart_col1:
        st.subheader("Spending by category")
        st.bar_chart(category_totals)
        if not category_totals.empty:
            st.caption(
                f"Highest spending category: **{category_totals.index[0]}** "
                f"({money(float(category_totals.iloc[0]))})"
            )

    monthly_totals = (
        expenses_df.assign(month=expenses_df["date"].dt.to_period("M"))
        .groupby("month")["amount"]
        .sum()
        .sort_index()
    )
    monthly_totals.index = monthly_totals.index.strftime("%b %Y")

    with chart_col2:
        st.subheader("Monthly spending trend")
        st.line_chart(monthly_totals)

    st.subheader("Top 5 highest expenses")
    top_expenses = expenses_df.nlargest(5, "amount")[
        ["date", "category", "amount", "description"]
    ].copy()
    top_expenses["date"] = top_expenses["date"].dt.strftime("%d %b %Y")
    top_expenses["amount"] = top_expenses["amount"].map(money)
    st.dataframe(top_expenses, use_container_width=True, hide_index=True)

    with st.expander("View category summary"):
        category_summary = (
            expenses_df.groupby("category", as_index=False)["amount"]
            .sum()
            .sort_values("amount", ascending=False)
        )
        grand_total = float(category_summary["amount"].sum())
        category_summary["share"] = (
            category_summary["amount"] / grand_total * 100
            if grand_total > 0
            else 0.0
        )
        category_summary["share"] = category_summary["share"].map(
            lambda value: f"{value:.1f}%"
        )
        category_summary["amount"] = category_summary["amount"].map(money)
        st.dataframe(
            category_summary.rename(
                columns={
                    "category": "Category",
                    "amount": "Total spent",
                    "share": "Share of spending",
                }
            ),
            use_container_width=True,
            hide_index=True,
        )


# -------------------------------------------------------------------
# Edit transaction
# -------------------------------------------------------------------

st.divider()
st.header("✏️ Edit a transaction")

if expenses_df.empty:
    st.info("There are no transactions available to edit.")
else:
    edit_lookup = expenses_df.set_index("id", drop=False)
    edit_ids = expenses_df["id"].astype(int).tolist()

    selected_edit_id = st.selectbox(
        "Choose a transaction",
        options=edit_ids,
        format_func=lambda expense_id: (
            f"#{expense_id} · "
            f"{edit_lookup.loc[expense_id, 'category']} · "
            f"{money(float(edit_lookup.loc[expense_id, 'amount']))} · "
            f"{pd.Timestamp(edit_lookup.loc[expense_id, 'date']).date()}"
        ),
        key="edit_transaction_id",
    )
    selected_edit = edit_lookup.loc[selected_edit_id]

    with st.form("edit_transaction_form"):
        edit_col1, edit_col2 = st.columns(2)
        with edit_col1:
            edited_date = st.date_input(
                "Date",
                value=pd.Timestamp(selected_edit["date"]).date(),
                key="edited_date",
            )
            current_category = str(selected_edit["category"])
            category_index = (
                CATEGORIES.index(current_category)
                if current_category in CATEGORIES
                else 0
            )
            edited_category = st.selectbox(
                "Category",
                CATEGORIES,
                index=category_index,
                key="edited_category",
            )
        with edit_col2:
            edited_amount = st.number_input(
                "Amount (₹)",
                min_value=0.01,
                value=float(selected_edit["amount"]),
                step=10.0,
                format="%.2f",
                key="edited_amount",
            )
            edited_description = st.text_input(
                "Description",
                value=str(selected_edit["description"]),
                max_chars=120,
                key="edited_description",
            )

        update_clicked = st.form_submit_button(
            "Save changes",
            type="primary",
            use_container_width=True,
        )

    if update_clicked:
        if edited_amount <= 0:
            st.error("Enter an amount greater than ₹0.")
        elif not edited_description.strip():
            st.error("Description cannot be empty.")
        else:
            row_mask = st.session_state.expenses["id"] == selected_edit_id
            st.session_state.expenses.loc[row_mask, "date"] = edited_date
            st.session_state.expenses.loc[row_mask, "category"] = edited_category
            st.session_state.expenses.loc[row_mask, "amount"] = float(edited_amount)
            st.session_state.expenses.loc[row_mask, "description"] = (
                edited_description.strip()
            )
            st.success("Transaction updated.")
            st.rerun()


# -------------------------------------------------------------------
# Delete transaction with confirmation
# -------------------------------------------------------------------

st.divider()
st.header("🗑️ Delete a transaction")

if st.session_state.expenses.empty:
    st.info("There are no transactions available to delete.")
else:
    delete_lookup = st.session_state.expenses.set_index("id", drop=False)
    delete_ids = st.session_state.expenses["id"].astype(int).tolist()

    selected_delete_id = st.selectbox(
        "Choose a transaction to delete",
        options=delete_ids,
        format_func=lambda expense_id: (
            f"#{expense_id} · "
            f"{delete_lookup.loc[expense_id, 'category']} · "
            f"{money(float(delete_lookup.loc[expense_id, 'amount']))} · "
            f"{delete_lookup.loc[expense_id, 'date']}"
        ),
        key="delete_transaction_id",
    )

    if st.button("Delete selected transaction", key="request_delete"):
        st.session_state.confirm_delete_id = int(selected_delete_id)
        st.rerun()

    pending_delete_id = st.session_state.confirm_delete_id

    # Clear a stale confirmation if that transaction no longer exists.
    if (
        pending_delete_id is not None
        and pending_delete_id not in st.session_state.expenses["id"].tolist()
    ):
        st.session_state.confirm_delete_id = None
        pending_delete_id = None

    if pending_delete_id is not None:
        st.warning(
            f"Are you sure you want to delete transaction #{pending_delete_id}? "
            "This cannot be undone in the current session."
        )
        confirm_col1, confirm_col2 = st.columns(2)

        with confirm_col1:
            if st.button(
                "Yes, delete it",
                type="primary",
                key="confirm_delete",
                use_container_width=True,
            ):
                st.session_state.expenses = st.session_state.expenses[
                    st.session_state.expenses["id"] != pending_delete_id
                ].reset_index(drop=True)
                st.session_state.confirm_delete_id = None
                st.success("Transaction deleted.")
                st.rerun()

        with confirm_col2:
            if st.button(
                "Cancel",
                key="cancel_delete",
                use_container_width=True,
            ):
                st.session_state.confirm_delete_id = None
                st.rerun()


# -------------------------------------------------------------------
# Footer
# -------------------------------------------------------------------

st.divider()
st.caption(
    "Built with Python, Streamlit and Pandas · "
    "Portfolio demo with fictional sample data · "
    "Session-only changes · No shared database"
)
