from __future__ import annotations

from datetime import date

import pandas as pd
import plotly.express as px
import streamlit as st

from utils.db import init_db, seed_defaults
from utils.repository import (
    add_transaction,
    category_expense_by_month,
    get_budgets,
    get_daily_expenses_last_30d,
    get_month_summary,
    get_transactions,
    upsert_budget,
)

st.set_page_config(page_title="Finanzas | Lock In OS", page_icon="💸", layout="wide")
init_db()
seed_defaults()

st.title("💸 Finanzas")
month = st.selectbox("Mes", [date.today().strftime("%Y-%m")], index=0)

subtabs = st.tabs(["Resumen", "Transacciones", "Presupuesto", "Reportes"])

with subtabs[0]:
    summary = get_month_summary(month)
    c1, c2, c3 = st.columns(3)
    c1.metric("Ingresos", f"${summary['income']:,.2f}")
    c2.metric("Gastos", f"${summary['expense']:,.2f}")
    c3.metric("Balance", f"${summary['balance']:,.2f}")

    budgets = get_budgets(month)
    total_budget = budgets["amount"].sum() if not budgets.empty else 0
    pct = (summary["expense"] / total_budget * 100) if total_budget > 0 else 0
    st.progress(min(pct / 100, 1.0), text=f"Uso de presupuesto: {pct:.1f}%")

    by_cat = category_expense_by_month(month)
    if not by_cat.empty:
        st.dataframe(by_cat, use_container_width=True, hide_index=True)
        top_cat = by_cat.iloc[0]
        st.info(f"Mayor fuga del mes: {top_cat['category']} (${top_cat['spent']:,.2f}).")
    else:
        st.info("Aún no hay gastos registrados este mes.")

with subtabs[1]:
    st.subheader("Nueva transacción")
    with st.form("new_tx", clear_on_submit=True):
        f1, f2, f3 = st.columns(3)
        tx_date = f1.date_input("Fecha", value=date.today())
        tx_type = f2.selectbox("Tipo", ["expense", "income"], format_func=lambda x: "Gasto" if x == "expense" else "Ingreso")
        amount = f3.number_input("Monto", min_value=0.0, step=1.0)

        f4, f5, f6 = st.columns(3)
        category = f4.text_input("Categoría", value="Comida")
        payment_method = f5.selectbox("Método", ["debito", "credito", "efectivo", "transferencia"])
        is_recurring = f6.checkbox("Recurrente")
        note = st.text_input("Nota")
        submitted = st.form_submit_button("Guardar")
        if submitted:
            add_transaction(str(tx_date), tx_type, float(amount), category, payment_method, note, is_recurring)
            st.success("Transacción guardada.")

    st.subheader("Historial")
    d1, d2 = st.columns(2)
    start = d1.date_input("Desde", value=date.today().replace(day=1))
    end = d2.date_input("Hasta", value=date.today())
    tx = get_transactions(str(start), str(end))
    if not tx.empty:
        st.dataframe(tx, use_container_width=True, hide_index=True)
    else:
        st.info("Sin movimientos para el rango seleccionado.")

with subtabs[2]:
    st.subheader("Presupuesto mensual por categoría")
    budgets = get_budgets(month)
    if budgets.empty:
        st.info("No hay categorías aún.")
    else:
        for _, row in budgets.iterrows():
            col1, col2 = st.columns([2, 1])
            col1.write(row["category"])
            new_amount = col2.number_input(
                f"budget_{row['category']}",
                label_visibility="collapsed",
                value=float(row["amount"]),
                step=10.0,
            )
            if new_amount != float(row["amount"]):
                upsert_budget(month, row["category"], new_amount)

        expenses = category_expense_by_month(month)
        merged = budgets.merge(expenses, on="category", how="left").fillna({"spent": 0})
        merged["pct_used"] = merged.apply(lambda x: (x["spent"] / x["amount"] * 100) if x["amount"] > 0 else 0, axis=1)
        st.dataframe(merged[["category", "amount", "spent", "pct_used"]], use_container_width=True, hide_index=True)

with subtabs[3]:
    st.subheader("Tendencia de gasto diario (30 días)")
    trend = get_daily_expenses_last_30d()
    if not trend.empty:
        fig = px.line(trend, x="tx_date", y="spent", markers=True)
        st.plotly_chart(fig, use_container_width=True)

        by_cat = category_expense_by_month(month)
        if not by_cat.empty:
            pie = px.pie(by_cat, names="category", values="spent")
            st.plotly_chart(pie, use_container_width=True)
    else:
        st.info("No hay datos suficientes para reportes.")
