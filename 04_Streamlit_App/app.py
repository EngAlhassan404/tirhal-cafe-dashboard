from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="ترحال كافيه | لوحة المبيعات والأرباح",
    page_icon="☕",
    layout="wide",
)

# Clean white & blue styling matching user preference
st.markdown(
    """
    <style>
    .stApp { background-color: #ffffff; color: #0f172a; }
    h1, h2, h3 { color: #1e3a8a; }
    div[data-testid="stMetric"] {
        background: #f8fafc;
        border: 1px solid #bfdbfe;
        border-radius: 12px;
        padding: 14px 16px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

DATA_PATH = Path(__file__).resolve().parent.parent / "02_Cleaned_Data" / "tirhal_cafe_sales_clean.csv"


@st.cache_data(ttl=60)
def load_data(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, encoding="utf-8-sig")
    df["التاريخ_dt"] = pd.to_datetime(df["التاريخ_dt"], errors="coerce")
    return df


df = load_data(DATA_PATH)
completed = df[df["حالة_الطلب"] == "مكتمل"].copy()

st.title("☕ ترحال كافيه | لوحة المبيعات والأرباح التفاعلية")
st.caption("متصلة مباشرةً بالبيانات المنظّفة (`tirhal_cafe_sales_clean.csv`) — تتحدث تلقائياً عند تحديث الملف المصدر")

# Sidebar filters
with st.sidebar:
    st.header("فلاتر التحليل")
    months = sorted(completed["الشهر"].dropna().unique())
    sel_months = st.multiselect("الشهر", months, default=months)

    categories = sorted(completed["التصنيف"].dropna().unique())
    sel_cats = st.multiselect("التصنيف", categories, default=categories)

    sections = sorted(completed["القسم"].dropna().unique())
    sel_secs = st.multiselect("القسم", sections, default=sections)

    shifts = sorted(completed["الوردية"].dropna().unique())
    sel_shifts = st.multiselect("الوردية", shifts, default=shifts)

mask = (
    completed["الشهر"].isin(sel_months)
    & completed["التصنيف"].isin(sel_cats)
    & completed["القسم"].isin(sel_secs)
    & completed["الوردية"].isin(sel_shifts)
)
f = completed[mask]

if f.empty:
    st.warning("لا توجد بيانات مطابقة للفلاتر المختارة.")
    st.stop()

# KPIs
gross_rev = f["الاجمالي_YER"].sum()
gross_profit = f["الربح_الجمالي_YER"].sum()
margin = (gross_profit / gross_rev * 100) if gross_rev else 0
orders = f["رقم_الفاتورة"].nunique()
aov = gross_rev / orders if orders else 0
units = f["الكمية"].sum()

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("إجمالي المبيعات (YER)", f"{gross_rev:,.0f}")
c2.metric("إجمالي الربح (YER)", f"{gross_profit:,.0f}")
c3.metric("هامش الربح", f"{margin:.1f}%")
c4.metric("عدد الفواتير", f"{orders:,}")
c5.metric("متوسط الفاتورة (YER)", f"{aov:,.0f}")

st.divider()

# Row 1: Monthly + Category
col_a, col_b = st.columns(2)
with col_a:
    m_df = f.groupby("الشهر", as_index=False)["الاجمالي_YER"].sum().sort_values("الشهر")
    fig_m = px.line(m_df, x="الشهر", y="الاجمالي_YER", markers=True, title="الاتجاه الشهري للمبيعات (YER)")
    fig_m.update_traces(line_color="#2563eb", line_width=3)
    fig_m.update_layout(plot_bgcolor="#ffffff", paper_bgcolor="#ffffff", yaxis_title="المبيعات (YER)")
    st.plotly_chart(fig_m, use_container_width=True)

with col_b:
    cat_df = f.groupby("التصنيف", as_index=False)["الاجمالي_YER"].sum().sort_values("الاجمالي_YER", ascending=True)
    fig_cat = px.bar(cat_df, x="الاجمالي_YER", y="التصنيف", orientation="h", title="المبيعات حسب التصنيف (YER)", color_discrete_sequence=["#2563eb"])
    fig_cat.update_layout(plot_bgcolor="#ffffff", paper_bgcolor="#ffffff", xaxis_title="المبيعات (YER)", yaxis_title="")
    st.plotly_chart(fig_cat, use_container_width=True)

# Row 2: Peak Hours + Section
col_c, col_d = st.columns(2)
with col_c:
    h_df = f.groupby("الساعة", as_index=False)["الاجمالي_YER"].sum().sort_values("الساعة")
    fig_h = px.bar(h_df, x="الساعة", y="الاجمالي_YER", title="ساعات الذروة التشغيلية (المبيعات حسب الساعة)", color_discrete_sequence=["#3b82f6"])
    fig_h.update_layout(plot_bgcolor="#ffffff", paper_bgcolor="#ffffff", xaxis_title="الساعة", yaxis_title="المبيعات (YER)")
    st.plotly_chart(fig_h, use_container_width=True)

with col_d:
    sec_df = f.groupby("القسم", as_index=False)["الاجمالي_YER"].sum().sort_values("الاجمالي_YER", ascending=True)
    fig_s = px.bar(sec_df, x="الاجمالي_YER", y="القسم", orientation="h", title="المبيعات حسب القسم (YER)", color_discrete_sequence=["#1d4ed8"])
    fig_s.update_layout(plot_bgcolor="#ffffff", paper_bgcolor="#ffffff", xaxis_title="المبيعات (YER)", yaxis_title="")
    st.plotly_chart(fig_s, use_container_width=True)

# Row 3: Top Products
top_df = f.groupby("اسم_الصنف", as_index=False)[["الاجمالي_YER", "الكمية", "الربح_الجمالي_YER"]].sum().sort_values("الاجمالي_YER", ascending=False).head(10)
fig_t = px.bar(top_df.sort_values("الاجمالي_YER"), x="الاجمالي_YER", y="اسم_الصنف", orientation="h", title="أعلى 10 أصناف تحقيقاً للإيرادات (YER)", color_discrete_sequence=["#0284c7"])
fig_t.update_layout(plot_bgcolor="#ffffff", paper_bgcolor="#ffffff", xaxis_title="المبيعات (YER)", yaxis_title="")
st.plotly_chart(fig_t, use_container_width=True)

with st.expander("عرض عينة من البيانات المنظفة (Data Preview)"):
    st.dataframe(f.head(100), use_container_width=True)
