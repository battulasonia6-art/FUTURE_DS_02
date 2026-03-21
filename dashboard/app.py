import streamlit as st
import plotly.express as px
import numpy as np
import os
import io
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
file_path = BASE_DIR / "outputs" / "advanced" / "enhanced_data.csv"
data = pd.read_csv(file_path)
st.set_page_config(layout="wide")

# ---------- GLOBAL UI FIXES ----------
st.markdown("""
<style>
.block-container {padding-top:0rem;}
header {visibility:hidden;}

.stApp {
    background: linear-gradient(120deg,#0a192f,#112240,#1f4068);
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#0a192f,#112240);
}

h1,h2,h3,h4,h5,h6,p,label,div,span {
    color:white !important;
}

/* Glass KPI cards */
.glass {
    background: rgba(255,255,255,0.08);
    border-radius:16px;
    padding:20px;
    text-align:center;
    backdrop-filter: blur(10px);
    box-shadow: 0 8px 32px rgba(0,0,0,0.35);
    transition:0.3s;
}
.glass:hover {
    transform: translateY(-6px);
}

/* Visible download button */
div.stDownloadButton > button {
    background:#1f77b4;
    color:white;
    font-weight:bold;
    border-radius:10px;
    padding:10px 18px;
    border:none;
}

/* Dataframe readable */
[data-testid="stDataFrame"] {background:white;}
</style>
""", unsafe_allow_html=True)

# ---------- LOAD DATA ----------
@st.cache_data
def load_data():
    path = "../outputs/advanced/enhanced_data.csv"
    df = pd.read_csv(path)
    df.columns = df.columns.str.strip().str.lower()
    for col in ["tenure","monthlycharges","totalcharges"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df.dropna()

df = load_data()

# ---------- HEADER ----------
st.markdown("""
<h1>🚀 SaaS Customer Retention Intelligence Dashboard</h1>
""", unsafe_allow_html=True)

# ---------- FILTERS ----------
st.sidebar.header("Filters")
contract_filter = st.sidebar.multiselect("Contract Type", df["contract"].unique(), df["contract"].unique())
churn_filter = st.sidebar.multiselect("Churn Status", df["churn"].unique(), df["churn"].unique())
filtered = df[(df["contract"].isin(contract_filter)) & (df["churn"].isin(churn_filter))]

total = len(filtered)

# --- Robust churn calculation from real dataset ---
churn_series = filtered["churn"].astype(str).str.strip().str.lower()

if churn_series.isin(["yes","no"]).any():
    churn_rate = round((churn_series=="yes").mean()*100,2)
elif churn_series.isin(["1","0"]).any():
    churn_rate = round((churn_series=="1").mean()*100,2)
elif churn_series.isin(["true","false"]).any():
    churn_rate = round((churn_series=="true").mean()*100,2)
else:
    churn_rate = round(pd.to_numeric(churn_series, errors="coerce").fillna(0).mean()*100,2)

# --- True averages from dataset ---
avg_tenure = round(pd.to_numeric(filtered["tenure"], errors="coerce").mean(),1)
avg_monthly = round(pd.to_numeric(filtered["monthlycharges"], errors="coerce").mean(),2)
def kpi(label,value):
    st.markdown(f"<div class='glass'><h3>{label}</h3><h2>{value}</h2></div>", unsafe_allow_html=True)

c1,c2,c3,c4 = st.columns(4)
with c1: kpi("Total Customers", total)
with c2: kpi("Churn Rate", f"{churn_rate}%")
with c3: kpi("Average Tenure", f"{avg_tenure} months")
with c4: kpi("Average Monthly Charges", f"${avg_monthly}")

# ---------- NAVIGATION TABS ----------
tab1, tab2, tab3 = st.tabs(["📊 Analytics","📈 Trends","📄 Executive Report"])

# ---------- TAB 1 ----------
with tab1:
    st.subheader("Customer Insights")
    col1,col2 = st.columns(2)

    with col1:
        fig1 = px.histogram(filtered, x="contract", color="churn", barmode="group")
        st.plotly_chart(fig1, use_container_width=True)

    with col2:
        fig2 = px.scatter(filtered, x="tenure", y="monthlycharges", color="churn")
        st.plotly_chart(fig2, use_container_width=True)

    st.subheader("Cohort Retention Heatmap")
    filtered["tenure_group"] = pd.cut(filtered["tenure"], bins=6).astype(str)
    cohort = pd.crosstab(filtered["tenure_group"], filtered["contract"])
    fig_cohort = px.imshow(cohort, text_auto=True, aspect="auto")
    st.plotly_chart(fig_cohort, use_container_width=True)

# ---------- TAB 2 ----------
with tab2:
    st.subheader("Retention Trend")
    trend = filtered.groupby("tenure")["monthlycharges"].mean().reset_index()
    fig3 = px.line(trend, x="tenure", y="monthlycharges")
    st.plotly_chart(fig3, use_container_width=True)

    st.subheader("Churn Drivers")
    fig4 = px.box(filtered, x="churn", y="monthlycharges")
    st.plotly_chart(fig4, use_container_width=True)

# ---------- TAB 3 ----------
with tab3:
    st.subheader("Auto Executive Insights")

    churn_contract = filtered.groupby("contract")["churn"].apply(lambda x:(x=="yes").mean()*100)
    worst_contract = churn_contract.idxmax()

    st.markdown(f"""
    • Highest churn occurs in **{worst_contract} contracts**  
    • Customers with shorter tenure show higher exit rates  
    • Higher monthly charges strongly correlate with churn  
    • Long-term contracts improve retention stability  
    """)

    st.subheader("Download Executive PDF Report")

    def create_pdf():
        buffer = io.BytesIO()
        styles = getSampleStyleSheet()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        content = []
        content.append(Paragraph("Customer Retention Executive Report", styles["Title"]))
        content.append(Spacer(1,12))
        data=[["Metric","Value"],
              ["Total Customers",str(total)],
              ["Churn Rate",f"{churn_rate}%"],
              ["Avg Tenure",f"{avg_tenure} months"],
              ["Avg Monthly Charges",f"${avg_monthly}"]]
        content.append(Table(data))
        doc.build(content)
        buffer.seek(0)
        return buffer

    pdf = create_pdf()
    st.download_button("⬇ Download Executive PDF Report", pdf, "Executive_Report.pdf")

# ---------- DATA ----------
st.subheader("Data Preview")
st.dataframe(filtered, use_container_width=True, height=500)