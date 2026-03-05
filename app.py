from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


st.set_page_config(page_title="Sales Dashboard Pro", page_icon=":bar_chart:", layout="wide")

DATA_DIR = Path("data")
TRANSACTIONS_PATH = DATA_DIR / "transactions.csv"
ITEM_MASTER_PATH = DATA_DIR / "item_master.csv"
COUNTRY_MASTER_PATH = DATA_DIR / "country_master.csv"


@st.cache_data
def load_data() -> pd.DataFrame:
    tx = pd.read_csv(TRANSACTIONS_PATH)
    items = pd.read_csv(ITEM_MASTER_PATH)
    countries = pd.read_csv(COUNTRY_MASTER_PATH)

    tx["transaction_date"] = pd.to_datetime(tx["transaction_date"])
    tx["year_month"] = tx["transaction_date"].dt.to_period("M").astype(str)

    df = tx.merge(items, on="item_code", how="left").merge(countries, on="country_code", how="left")
    return df


def pct_change(curr: float, prev: float) -> str:
    if prev == 0:
        return "N/A"
    return f"{(curr - prev) / prev * 100:.1f}%"


st.title("Sales Dashboard Pro")
st.caption("실무형 예시: 요약 / 분석 / 원장 탭 구조")

if not (TRANSACTIONS_PATH.exists() and ITEM_MASTER_PATH.exists() and COUNTRY_MASTER_PATH.exists()):
    st.error("데이터 파일이 없습니다. 먼저 `python generate_data.py`를 실행하세요.")
    st.stop()

df = load_data()

with st.sidebar:
    st.header("필터")
    years = ["전체"] + sorted(df["year"].unique().tolist())
    selected_year = st.selectbox("연도", years, index=0)
    months = ["전체"] + list(range(1, 13))
    selected_month = st.selectbox("월", months, index=0)
    trade_types = sorted(df["trade_type"].unique().tolist())
    selected_types = st.multiselect("거래구분", trade_types, default=trade_types)
    country_options = ["전체"] + sorted(df["country_name"].dropna().unique().tolist())
    selected_country = st.selectbox("국가", country_options, index=0)
    item_options = ["전체"] + sorted(df["item_name"].dropna().unique().tolist())
    selected_item = st.selectbox("품목", item_options, index=0)

filtered = df[df["trade_type"].isin(selected_types)].copy()
if selected_year != "전체":
    filtered = filtered[filtered["year"] == selected_year]
if selected_month != "전체":
    filtered = filtered[filtered["month"] == selected_month]
if selected_country != "전체":
    filtered = filtered[filtered["country_name"] == selected_country]
if selected_item != "전체":
    filtered = filtered[filtered["item_name"] == selected_item]

if filtered.empty:
    st.warning("선택한 조건에 맞는 데이터가 없습니다.")
    st.stop()

tab1, tab2, tab3 = st.tabs(["요약", "분석", "원장"])

with tab1:
    st.subheader("핵심 KPI")

    latest_month = filtered["transaction_date"].dt.to_period("M").max()
    prev_month = latest_month - 1
    same_month_prev_year = latest_month - 12

    curr_df = filtered[filtered["transaction_date"].dt.to_period("M") == latest_month]
    prev_df = filtered[filtered["transaction_date"].dt.to_period("M") == prev_month]
    yoy_df = filtered[filtered["transaction_date"].dt.to_period("M") == same_month_prev_year]

    curr_total = float(curr_df["amount_krw"].sum())
    prev_total = float(prev_df["amount_krw"].sum())
    yoy_total = float(yoy_df["amount_krw"].sum())

    curr_import = float(curr_df.loc[curr_df["trade_type"] == "수입", "amount_krw"].sum())
    curr_export = float(curr_df.loc[curr_df["trade_type"] == "수출", "amount_krw"].sum())
    dependency = (curr_import / curr_total * 100) if curr_total else 0
    export_ratio = (curr_export / curr_total * 100) if curr_total else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("당월 총액", f"{curr_total:,.0f} 원", pct_change(curr_total, prev_total))
    c2.metric("전년동월 대비", f"{pct_change(curr_total, yoy_total)}")
    c3.metric("수입 의존도", f"{dependency:.1f}%")
    c4.metric("수출 비중", f"{export_ratio:.1f}%")

    pie_data = curr_df.groupby("trade_type", as_index=False)["amount_krw"].sum()
    ym_data = filtered.groupby("year_month", as_index=False)["amount_krw"].sum().sort_values("year_month")

    p_col, t_col = st.columns(2)
    with p_col:
        fig_pie = px.pie(
            pie_data,
            names="trade_type",
            values="amount_krw",
            hole=0.35,
            title=f"{latest_month} 수입/수출 비중",
        )
        st.plotly_chart(fig_pie, use_container_width=True)
    with t_col:
        fig_trend = px.line(
            ym_data,
            x="year_month",
            y="amount_krw",
            markers=True,
            title="월별 총액 추이",
            labels={"year_month": "연월", "amount_krw": "금액(원)"},
        )
        st.plotly_chart(fig_trend, use_container_width=True)

with tab2:
    st.subheader("국가/품목 분석")

    month_type = (
        filtered.groupby(["month", "trade_type"], as_index=False)["amount_krw"]
        .sum()
        .sort_values(["month", "trade_type"])
    )
    fig_month = px.bar(
        month_type,
        x="month",
        y="amount_krw",
        color="trade_type",
        barmode="group",
        title="월별 수출입 금액",
        labels={"month": "월", "amount_krw": "금액(원)", "trade_type": "거래구분"},
    )
    st.plotly_chart(fig_month, use_container_width=True)

    country_data = (
        filtered.groupby(["country_name", "trade_type"], as_index=False)["amount_krw"]
        .sum()
        .sort_values("amount_krw", ascending=False)
    )
    fig_country = px.bar(
        country_data,
        x="country_name",
        y="amount_krw",
        color="trade_type",
        barmode="group",
        title="국가별 수출입 금액",
        labels={"country_name": "국가", "amount_krw": "금액(원)", "trade_type": "거래구분"},
    )
    st.plotly_chart(fig_country, use_container_width=True)

    item_data = (
        filtered.groupby(["item_name", "trade_type"], as_index=False)["amount_krw"]
        .sum()
        .sort_values("amount_krw", ascending=False)
        .head(20)
    )
    fig_item = px.bar(
        item_data,
        x="amount_krw",
        y="item_name",
        color="trade_type",
        barmode="group",
        orientation="h",
        title="품목별 수출입 금액 TOP 20",
        labels={"item_name": "품목", "amount_krw": "금액(원)", "trade_type": "거래구분"},
    )
    st.plotly_chart(fig_item, use_container_width=True)

with tab3:
    st.subheader("거래 원장")

    show_cols = [
        "transaction_id",
        "transaction_date",
        "trade_type",
        "country_name",
        "region",
        "item_code",
        "item_name",
        "category",
        "quantity",
        "unit_price_fc",
        "currency",
        "fx_rate",
        "amount_fc",
        "amount_krw",
    ]
    st.dataframe(
        filtered[show_cols].sort_values("transaction_date", ascending=False),
        use_container_width=True,
        hide_index=True,
    )
    csv_bytes = filtered[show_cols].to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
    st.download_button(
        "현재 필터 결과 CSV 다운로드",
        data=csv_bytes,
        file_name="filtered_transactions.csv",
        mime="text/csv",
    )
