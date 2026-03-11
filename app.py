from __future__ import annotations

from datetime import date

import streamlit as st

from utils.db import init_db, seed_defaults
from utils.repository import (
    get_habits,
    get_month_summary,
    pending_tasks_count,
    today_expense,
    upsert_habit,
)

st.set_page_config(page_title="Lock In OS", page_icon="🔒", layout="wide")

init_db()
seed_defaults()

TODAY = date.today().isoformat()
CURRENT_MONTH = date.today().strftime("%Y-%m")

st.title("🔒 Lock In OS")
st.caption(f"{TODAY} · Hoy toca cumplir, no negociar.")

summary = get_month_summary(CURRENT_MONTH)
expense_today = today_expense()
pending_tasks = pending_tasks_count()

habit_df = get_habits(TODAY)
habits = [
    "Salir de casa/cuarto",
    "Ejercicio",
    "Vitaminas",
    "Ajedrez",
    "Alimentación OK",
    "Cierre del día",
]
completed_map = {row["name"]: bool(row["completed"]) for _, row in habit_df.iterrows()} if not habit_df.empty else {}
habit_score = round(100 * sum(completed_map.get(h, False) for h in habits) / len(habits))

c1, c2, c3, c4 = st.columns(4)
c1.metric("Balance del mes", f"${summary['balance']:,.2f}")
c2.metric("Gasto de hoy", f"${expense_today:,.2f}")
c3.metric("Habits score", f"{habit_score}%")
c4.metric("Pendientes críticos", pending_tasks)

st.subheader("Quick Actions")
qa1, qa2, qa3, qa4, qa5 = st.columns(5)
qa1.page_link("pages/01_Finanzas.py", label="+ Agregar gasto", icon="💸")
qa2.page_link("pages/02_Salud.py", label="+ Agregar comida", icon="🥗")
qa3.page_link("pages/02_Salud.py", label="+ Agregar ejercicio", icon="🏋️")
qa4.page_link("pages/03_Habitos_y_Focus.py", label="+ Marcar vitaminas", icon="💊")
qa5.page_link("pages/04_Pendientes_y_Milestones.py", label="+ Agregar pendiente", icon="📅")

st.subheader("Estado de hábitos de hoy")
for habit in habits:
    default = completed_map.get(habit, False)
    value = st.checkbox(habit, value=default, key=f"habit_{habit}")
    if value != default:
        upsert_habit(TODAY, habit, value)

st.subheader("Alertas")
if summary["balance"] < 0:
    st.error("Tu balance del mes está negativo. Revisa la tab de Finanzas > Presupuesto.")
else:
    st.success("Vas en control financiero este mes. Mantén el ritmo.")

if pending_tasks > 0:
    st.warning(f"Tienes {pending_tasks} pendientes abiertos para revisar hoy.")
else:
    st.info("No hay pendientes críticos. Buen trabajo.")
