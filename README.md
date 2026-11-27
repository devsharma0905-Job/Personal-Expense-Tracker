# Personal Expense Tracker

A Python-based expense tracking application built with Streamlit and SQLite. It helps users record, manage, analyze, and monitor their daily expenses through an interactive dashboard.

## Features

- **Add Expenses:** Record expenses with dates, categories, amounts, and descriptions.
- **Edit and Delete:** Update existing transactions or delete them with confirmation.
- **Search and Filter:** Find transactions using search, category filters, and date ranges.
- **Sorting:** Sort transactions by date or amount.
- **Expense Dashboard:** View total transactions, average expense, highest expense, and top spending category.
- **Spending Analysis:** Analyze category-wise and monthly expenses using charts.
- **Monthly Budget:** Set a monthly budget and monitor spending progress with alerts.
- **Top Expenses:** Identify the five highest expenses.
- **CSV Export:** Download transaction records for further analysis.
- **Data Storage:** Store expense records and budget settings in an SQLite database.

## Technologies Used

- Python
- Streamlit
- SQLite
- Pandas

## Installation and Setup

1. Clone this repository:

   ```bash
   git clone YOUR_GITHUB_REPOSITORY_URL
   ```

2. Navigate to the project folder:

   ```bash
   cd Expense-Tracker
   ```

3. Create a virtual environment:

   ```bash
   python -m venv .venv
   ```

4. Activate the virtual environment on Windows:

   ```bash
   .venv\Scripts\activate
   ```

5. Install the required packages:

   ```bash
   python -m pip install -r requirements.txt
   ```

## Run the Application

Start the application using:

```bash
python -m streamlit run app.py
```

The application will open in your web browser.

## Project Structure

```text
Expense-Tracker/
│
├── app.py
├── requirements.txt
├── .gitignore
└── README.md
```

The SQLite database (`expenses.db`) is created locally when the application runs.

## Purpose

This project was developed to practice Python programming, database management, data analysis, and building interactive applications.

