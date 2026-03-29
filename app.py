import streamlit as st
import pandas as pd
import ssl

st.set_page_config(layout="wide")

# ---- MOBILE CSS ----
st.markdown("""
<style>
@media (max-width: 768px) {
    div[data-testid="column"] {
        width: 100% !important;
    }
}
</style>
""", unsafe_allow_html=True)

# ---- TITLE ----
st.markdown("<h2 style='text-align:center; color:#e5e5e5;'>Trading Dashboard</h2>", unsafe_allow_html=True)

# ---- LOAD DATA ----
ssl._create_default_https_context = ssl._create_unverified_context

url = "https://docs.google.com/spreadsheets/d/1GdHpFGUkb4CgBOQ6WrdZInfKmOB-dALJLi15DViDg3I/export?format=csv&gid=0"
df = pd.read_csv(url)

# ---- CLEAN DATA ----
df.columns = df.columns.str.strip()

df['Equity'] = df['Equity'].astype(str).str.strip()
df['Profit'] = pd.to_numeric(df['Profit'], errors='coerce').fillna(0)
df['Entry'] = pd.to_numeric(df['Entry'], errors='coerce').fillna(0)
df['Date'] = pd.to_datetime(df['Date'], dayfirst=True, errors='coerce')

# ---- ADD YEAR & MONTH ----
df['Year'] = df['Date'].dt.year
df['Month'] = df['Date'].dt.month_name()

# ---- FILTER UI ----
col1, col2 = st.columns(2)

with col1:
    selected_year = st.selectbox("Year", sorted(df['Year'].dropna().unique()))

with col2:
    selected_month = st.selectbox("Month", df['Month'].dropna().unique())

# ---- EQUITY TOGGLE ----
equity_options = ["All"] + sorted(df['Equity'].dropna().unique().tolist())

selected_equity = st.radio(
    "",
    equity_options,
    horizontal=True
)

# ---- APPLY FILTER ----
filtered_df = df[
    (df['Year'] == selected_year) &
    (df['Month'] == selected_month)
]

if selected_equity != "All":
    filtered_df = filtered_df[
        filtered_df['Equity'] == selected_equity
    ]

# ---- EMPTY CHECK ----
if filtered_df.empty:
    st.warning("No data available")
    st.stop()

# ---- CALCULATIONS ----
equity = ", ".join(filtered_df['Equity'].unique())
total_profit = int(filtered_df['Profit'].sum())
total_investment = int(filtered_df['Entry'].sum())

people_count = 3
per_head = int(total_profit / people_count) if people_count > 0 else 0

# ---- TREND DATA ----
df_sorted = filtered_df.sort_values("Date")
profit_trend = df_sorted['Profit'].tolist()
entry_trend = df_sorted['Entry'].tolist()

# ---- SMOOTH CURVE ----
def mini_chart(data, color="#00c6ff"):
    if len(data) < 2:
        return ""

    max_val = max(data)
    points = []

    for i, val in enumerate(data):
        x = (i / (len(data)-1)) * 100
        y = 40 - (val / max_val * 40) if max_val != 0 else 40
        points.append((x, y))

    path = f"M {points[0][0]} {points[0][1]}"

    for i in range(1, len(points)):
        x1, y1 = points[i-1]
        x2, y2 = points[i]

        cx1 = x1 + (x2 - x1) / 3
        cy1 = y1
        cx2 = x2 - (x2 - x1) / 3
        cy2 = y2

        path += f" C {cx1} {cy1}, {cx2} {cy2}, {x2} {y2}"

    return f"""
    <svg viewBox="0 0 100 40" width="100%" height="60">
        <path 
            d="{path}"
            fill="none"
            stroke="{color}"
            stroke-width="4"
            stroke-linecap="round"
        />
    </svg>
    """

# ---- CARD ----
def card(title, value, chart):
    return f"""
    <div style="
        width:100%;
        height:200px;
        background:linear-gradient(145deg,#111,#1a1a1a);
        border-radius:25px;
        padding:15px;
        color:white;
        display:flex;
        flex-direction:column;
        justify-content:space-between;
        box-shadow:0 8px 25px rgba(0,0,0,0.5);
    ">
        <div style="color:#aaa;">{title}</div>
        <div style="font-size:26px; font-weight:bold;">{value}</div>
        {chart}
    </div>
    """

# ---- LAYOUT ----
left, right = st.columns(2)

with left:
    st.markdown(
        card("Equity", equity, mini_chart(profit_trend, "#00c6ff")),
        unsafe_allow_html=True
    )

    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

    st.markdown(
        card("Per Head Profit", per_head, mini_chart(profit_trend, "#00ff87")),
        unsafe_allow_html=True
    )

with right:
    st.markdown("<div style='height:40px'></div>", unsafe_allow_html=True)

    st.markdown(
        card("Total Investment", total_investment, mini_chart(entry_trend, "#f7971e")),
        unsafe_allow_html=True
    )

    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

    st.markdown(
        card("Total Profit", total_profit, mini_chart(profit_trend, "#ff4d4d")),
        unsafe_allow_html=True
    )