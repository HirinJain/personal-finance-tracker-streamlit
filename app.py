import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from datetime import date
from pathlib import Path

st.set_page_config(
    page_title="Personal Finance Tracker",
    page_icon="💸",
    layout="wide",
    initial_sidebar_state="expanded"
)

CSV_FILE = Path(__file__).with_name("finance_data.csv")
COLUMNS = ["Date", "Amount", "Category", "Description"]

# ---------- Styling ----------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@600;700;800&display=swap');
    html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
    .stApp { background: #f5f7fb; }
    [data-testid="stSidebar"] { background: #101827; }
    [data-testid="stSidebar"] * { color: #eef2ff !important; }
    .block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 1440px; }
    h1, h2, h3 { font-family: 'Manrope', sans-serif; color: #152238; }
    .hero {
        background: linear-gradient(120deg, #18263e 0%, #263f68 100%);
        padding: 28px 32px; border-radius: 20px; color: white;
        margin-bottom: 22px; box-shadow: 0 12px 28px rgba(20,35,60,.12);
    }
    .hero h1 { color: white; margin: 0; font-size: 30px; }
    .hero p { color: #c8d5ea; margin: 7px 0 0 0; }
    .metric-card {
        background: white; border: 1px solid #e8edf5; border-radius: 16px;
        padding: 18px 20px; box-shadow: 0 4px 16px rgba(30,50,80,.04);
        min-height: 112px;
    }
    .metric-label { color: #718096; font-size: 13px; font-weight: 600; }
    .metric-value { color: #17263d; font-family: 'Manrope',sans-serif; font-size: 25px; font-weight: 800; margin-top: 7px; }
    .metric-note { color: #91a0b5; font-size: 12px; margin-top: 2px; }
    div[data-testid="stForm"] { background: white; padding: 22px; border-radius: 16px; border: 1px solid #e8edf5; }
    div[data-testid="stDataFrame"] { background: white; border-radius: 14px; }
    .section-caption { color: #77869b; font-size: 13px; margin-top: -10px; }
    div.stButton > button, div.stFormSubmitButton > button {
        border-radius: 10px; font-weight: 700; min-height: 42px;
    }
</style>
""", unsafe_allow_html=True)

# ---------- Data helpers ----------
def load_data():
    if not CSV_FILE.exists() or CSV_FILE.stat().st_size == 0:
        return pd.DataFrame(columns=COLUMNS)
    try:
        df = pd.read_csv(CSV_FILE)
    except Exception:
        return pd.DataFrame(columns=COLUMNS)
    for col in COLUMNS:
        if col not in df.columns:
            df[col] = ""
    df = df[COLUMNS].copy()
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce", dayfirst=True)
    df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce").fillna(0)
    df["Category"] = df["Category"].fillna("").astype(str)
    df["Description"] = df["Description"].fillna("").astype(str)
    return df.dropna(subset=["Date"]).reset_index(drop=True)

def save_data(df):
    out = df.copy()
    out["Date"] = pd.to_datetime(out["Date"]).dt.strftime("%d-%m-%Y")
    out.to_csv(CSV_FILE, index=False)

if "transactions" not in st.session_state:
    st.session_state.transactions = load_data()

df = st.session_state.transactions.copy()
df["Date"] = pd.to_datetime(df["Date"], errors="coerce", dayfirst=True)
df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce").fillna(0)
df["Category"] = df["Category"].fillna("").astype(str)
df = df.dropna(subset=["Date"]).copy()

def money(value):
    return f"₹{value:,.2f}"

def metric_card(label, value, note):
    st.markdown(
        f'<div class="metric-card"><div class="metric-label">{label}</div>'
        f'<div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>',
        unsafe_allow_html=True
    )

# ---------- Sidebar ----------
with st.sidebar:
    st.markdown("## 💸 FinTrack")
    st.caption("PERSONAL FINANCE MANAGER")
    st.divider()
    page = st.radio(
        "NAVIGATION",
        ["Overview", "Transactions", "Add Transaction", "Manage Data"],
        label_visibility="visible"
    )
    st.divider()
    st.caption("Your money, made clearer.")
    st.caption("Data is stored locally in finance_data.csv.")

# ---------- Header ----------
st.markdown(
    '<div class="hero"><h1>Personal Finance Tracker</h1>'
    '<p>Understand your spending, track your income, and stay in control of your money.</p></div>',
    unsafe_allow_html=True
)

# ---------- Overview ----------
if page == "Overview":
    income = df.loc[df["Amount"] > 0, "Amount"].sum()
    expenses = abs(df.loc[df["Amount"] < 0, "Amount"].sum())
    balance = income - expenses
    savings_rate = (balance / income * 100) if income > 0 else 0

    c1, c2, c3, c4 = st.columns(4)
    with c1: metric_card("TOTAL INCOME", money(income), "All recorded income")
    with c2: metric_card("TOTAL EXPENSES", money(expenses), "All recorded expenses")
    with c3: metric_card("CURRENT BALANCE", money(balance), "Income minus expenses")
    with c4: metric_card("SAVINGS RATE", f"{savings_rate:.1f}%", "Balance as a share of income")

    st.write("")
    left, right = st.columns([1.35, 1])
    with left:
        st.subheader("Cash flow")
        st.markdown('<p class="section-caption">Income and expenses over time</p>', unsafe_allow_html=True)
        if not df.empty:
            daily = df.assign(Month=df["Date"].dt.to_period("M").dt.to_timestamp())
            monthly = daily.pivot_table(index="Month", columns=df["Amount"].gt(0).map({True:"Income", False:"Expense"}), values="Amount", aggfunc=lambda x: x.abs().sum(), fill_value=0)
            fig, ax = plt.subplots(figsize=(8, 3.4))
            if "Income" in monthly: ax.plot(monthly.index, monthly["Income"], marker="o", linewidth=2.5, label="Income")
            if "Expense" in monthly: ax.plot(monthly.index, monthly["Expense"], marker="o", linewidth=2.5, label="Expenses")
            ax.set_ylabel("Amount (₹)")
            ax.grid(axis="y", alpha=.2)
            ax.spines[["top", "right", "left"]].set_visible(False)
            ax.legend(frameon=False)
            fig.tight_layout()
            st.pyplot(fig, use_container_width=True)
            plt.close(fig)
        else:
            st.info("Add your first transaction to see your cash-flow chart.")
    with right:
        st.subheader("Spending by category")
        st.markdown('<p class="section-caption">Where your money goes</p>', unsafe_allow_html=True)
        expense_df = df[df["Amount"] < 0].copy()
        if not expense_df.empty:
            category_totals = (
                expense_df.groupby("Category")["Amount"]
                .sum()
                .abs()
                .sort_values(ascending=False)
            )
            category_totals = pd.to_numeric(
                category_totals, errors="coerce"
            ).fillna(0).astype("float64")
            category_totals = category_totals[category_totals > 0]

            fig, ax = plt.subplots(figsize=(5, 3.4))
            if not category_totals.empty:
                ax.pie(
                    category_totals.to_numpy(dtype="float64"),
                    labels=category_totals.index.astype(str),
                    autopct="%1.0f%%",
                    startangle=90,
                    pctdistance=.78
                )
                ax.axis("equal")
            else:
                ax.text(0.5, 0.5, "No valid expense data", ha="center", va="center")
                ax.axis("off")
            fig.tight_layout()
            st.pyplot(fig, use_container_width=True)
            plt.close(fig)
        else:
            st.info("Your expense breakdown will appear here.")

    st.subheader("Recent transactions")
    if not df.empty:
        recent = df.sort_values("Date", ascending=False).head(5).copy()
        recent["Date"] = recent["Date"].dt.strftime("%d %b %Y")
        recent["Amount"] = recent["Amount"].map(money)
        st.dataframe(recent.rename(columns={"Date":"Date", "Amount":"Amount"}), use_container_width=True, hide_index=True)
    else:
        st.info("No transactions yet. Use **Add Transaction** to get started.")

# ---------- Transactions ----------
elif page == "Transactions":
    st.subheader("All transactions")
    st.markdown('<p class="section-caption">Search and filter your financial activity.</p>', unsafe_allow_html=True)
    if df.empty:
        st.info("No transactions found. Add a transaction to get started.")
    else:
        f1, f2, f3 = st.columns([1, 1, 1.4])
        with f1:
            txn_filter = st.selectbox("Type", ["All", "Income", "Expense"])
        with f2:
            categories = ["All"] + sorted([x for x in df["Category"].unique() if x])
            category_filter = st.selectbox("Category", categories)
        with f3:
            search = st.text_input("Search description", placeholder="e.g. groceries, rent...")
        filtered = df.copy()
        if txn_filter == "Income": filtered = filtered[filtered["Amount"] > 0]
        elif txn_filter == "Expense": filtered = filtered[filtered["Amount"] < 0]
        if category_filter != "All": filtered = filtered[filtered["Category"] == category_filter]
        if search.strip():
            filtered = filtered[filtered["Description"].str.contains(search, case=False, na=False)]
        show = filtered.sort_values("Date", ascending=False).copy()
        show["Date"] = pd.to_datetime(
            show["Date"], errors="coerce", dayfirst=True
        )
        show = show.dropna(subset=["Date"]).copy()
        show["Date"] = show["Date"].dt.strftime("%d-%m-%Y")
        show["Type"] = show["Amount"].apply(lambda x: "Income" if x > 0 else "Expense")
        show["Amount"] = show["Amount"].apply(lambda x: ("+" if x > 0 else "-") + money(abs(x)))
        st.dataframe(show[["Date", "Type", "Category", "Description", "Amount"]], use_container_width=True, hide_index=True)
        st.caption(f"Showing {len(filtered)} of {len(df)} transactions.")

# ---------- Add Transaction ----------
elif page == "Add Transaction":
    st.subheader("Add a transaction")
    st.markdown('<p class="section-caption">Record money coming in or going out.</p>', unsafe_allow_html=True)
    with st.form("add_transaction", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            txn_date = st.date_input("Date", value=date.today())
            txn_type = st.selectbox("Transaction type", ["Expense", "Income"])
            amount = st.number_input("Amount (₹)", min_value=0.01, step=100.0, format="%.2f")
        with col2:
            category = st.selectbox("Category", ["Food", "Groceries", "Transport", "Bills", "Shopping", "Entertainment", "Health", "Salary", "Education", "Other"])
            description = st.text_input("Description", placeholder="What was this transaction for?")
        submitted = st.form_submit_button("＋ Save transaction", use_container_width=True)
        if submitted:
            signed_amount = amount if txn_type == "Income" else -amount
            new_row = pd.DataFrame([{
                "Date": pd.Timestamp(txn_date),
                "Amount": signed_amount,
                "Category": category,
                "Description": description.strip() or "No description"
            }])
            st.session_state.transactions = pd.concat([st.session_state.transactions, new_row], ignore_index=True)
            save_data(st.session_state.transactions)
            st.success(f"{txn_type} of {money(amount)} added successfully.")
            st.rerun()

# ---------- Manage Data ----------
elif page == "Manage Data":
    st.subheader("Manage transactions")
    st.markdown('<p class="section-caption">Delete an incorrect transaction or export your records.</p>', unsafe_allow_html=True)
    if df.empty:
        st.info("There are no transactions to manage.")
    else:
        options = []
        for i, row in df.iterrows():
            options.append(f"{i} · {row['Date'].strftime('%d-%m-%Y')} · {row['Category']} · {money(abs(row['Amount']))} · {row['Description']}")
        selected = st.selectbox("Select a transaction", options)
        selected_index = int(selected.split(" · ", 1)[0])
        row = df.loc[selected_index]
        st.write(f"**{row['Category']}** · {row['Description']} · **{money(row['Amount'])}**")
        confirm = st.checkbox("I understand this transaction will be permanently removed from the CSV file.")
        if st.button("Delete selected transaction", type="primary", disabled=not confirm):
            st.session_state.transactions = st.session_state.transactions.drop(index=selected_index).reset_index(drop=True)
            save_data(st.session_state.transactions)
            st.success("Transaction deleted.")
            st.rerun()
        export_df = df.copy()
        export_df["Date"] = export_df["Date"].dt.strftime("%d-%m-%Y")
        st.download_button(
            "⬇ Download transactions as CSV",
            data=export_df.to_csv(index=False).encode("utf-8"),
            file_name="finance_transactions.csv",
            mime="text/csv"
        )

st.markdown("---")
st.caption("FinTrack · Personal Finance Tracker")
