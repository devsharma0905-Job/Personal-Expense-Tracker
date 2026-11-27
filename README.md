# Personal Expense Tracker

A personal expense-tracking dashboard built with **Python**, **Streamlit**, and **Pandas**. The app lets visitors explore a sample financial dashboard, record expenses during their session, monitor a monthly budget, analyse spending patterns, and export transactions as CSV files.

> **Portfolio demo:** This application uses fictional sample transactions and Streamlit session state. Each browser session has its own in-memory demo data. Changes are temporary and are not guaranteed to persist after the session ends or the app restarts. Do not enter real or sensitive financial information.

## Live Demo

[Open the deployed app](https://personal-expense-tracker-3ia2rrzp9dzcnnnsbnxwxc.streamlit.app/)

> If your Streamlit app uses a different URL, replace the link above with your actual deployed app URL.

## Features

- **Dashboard overview:** View total expenses, transaction count, average expense, and highest expense.
- **Add expenses:** Record a date, category, amount, and description.
- **Edit and delete:** Update or remove transactions, with a confirmation before deletion.
- **Monthly budget:** Set a budget, monitor spending progress, and receive threshold alerts.
- **Search and filters:** Search descriptions and categories, filter by date range or category, and sort transactions.
- **Spending analysis:** Explore category-wise spending, monthly trends, and the five highest expenses.
- **CSV export:** Download all transactions or only the currently filtered transactions.
- **Demo reset:** Restore the fictional sample data and default budget.

## Technology Stack

- **Python** — application logic
- **Streamlit** — interactive web application interface
- **Pandas** — tabular data handling, filtering, aggregation, and analysis
- **CSV** — transaction export

## Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/devsharma0905-Job/Personal-Expense-Tracker.git
cd Personal-Expense-Tracker
```

### 2. Create and activate a virtual environment

**Windows (Command Prompt):**

```bash
python -m venv .venv
.venv\\Scripts\\activate
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
python -m streamlit run app.py
```

Streamlit will display a local URL in the terminal. Open that URL in your browser.

## Project Structure

```text
Personal-Expense-Tracker/
├── app.py
├── README.md
├── requirements.txt
└── .gitignore
```

A local virtual environment (such as `.venv/`) should not be committed to Git.

## Data and Privacy

This public portfolio version is designed as an interactive demonstration:

- Each Streamlit browser session receives its own sample transactions and budget.
- Expense and budget changes are held in Streamlit session state.
- The app does not use a shared SQLite database for visitor transactions.
- Session data is temporary and may be lost when a session ends, the app restarts, or the hosting environment recycles the process.
- The sample transactions are fictional. Do not enter real personal or financial information.

This design makes the app suitable for recruiters and visitors to explore without sharing a common set of transactions. It is not intended to be a production financial service or a permanent personal-finance record system.

## Future Improvements

Possible extensions for a production-oriented version include:

- User authentication and account management
- Persistent database storage with per-user access controls
- Automated tests for core transaction and budget workflows
- More detailed reports and custom date-period comparisons

## Author

**Devanshu Sharma**

- GitHub: [devsharma0905-Job](https://github.com/devsharma0905-Job)
- Project repository: [Personal Expense Tracker](https://github.com/devsharma0905-Job/Personal-Expense-Tracker)
