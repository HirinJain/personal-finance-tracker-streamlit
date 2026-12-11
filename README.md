# Personal Finance Tracker

A Python + Streamlit personal finance dashboard.

## Features
- Dashboard with income, expenses, balance, and savings rate
- Monthly cash-flow and expense-category charts
- Add income and expense transactions
- Search and filter transactions
- Delete transactions and export data as CSV
- Local CSV storage (`finance_data.csv`)

## Run locally (Windows)

1. Extract the ZIP file.
2. Open the extracted project folder in VS Code.
3. Open the terminal and install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Start the frontend:

   ```bash
   python -m streamlit run app.py
   ```

5. Streamlit will open the app in your browser (usually `http://localhost:8501`).

Your transactions are stored in `finance_data.csv` in the project folder.
