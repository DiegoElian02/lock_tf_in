from __future__ import annotations

from datetime import date

import streamlit as st

from utils.db import init_db
from utils.repository import add_task, get_tasks, set_task_completed

st.set_page_config(page_title="Pendientes | Lock In OS", page_icon="📅", layout="wide")
init_db()

st.title("📅 Pendientes & Milestones")

with st.form("task_form", clear_on_submit=True):
    t1, t2 = st.columns(2)
    title = t1.text_input("Título")
    due = t2.date_input("Fecha límite", value=date.today())
    t3, t4 = st.columns(2)
    priority = t3.selectbox("Prioridad", ["high", "medium", "low"], format_func=lambda x: {"high": "Alta", "medium": "Media", "low": "Baja"}[x])
    category = t4.selectbox("Categoría", ["finanzas", "salud", "personal", "trabajo"])
    notes = st.text_area("Notas")
    if st.form_submit_button("Guardar pendiente") and title.strip():
        add_task(title.strip(), str(due), priority, category, notes)
        st.success("Pendiente guardado.")

st.subheader("Lista de pendientes")
tasks = get_tasks()
if tasks.empty:
    st.info("No hay pendientes.")
else:
    for _, task in tasks.iterrows():
        col1, col2 = st.columns([4, 1])
        status = bool(task["completed"])
        label = f"{task['title']} · {task['priority']} · vence {task['due_date'] or 'sin fecha'}"
        new_status = col1.checkbox(label, value=status, key=f"task_{int(task['id'])}")
        if new_status != status:
            set_task_completed(int(task["id"]), new_status)
        col2.write(task["category"])

st.subheader("Milestones sugeridos")
st.markdown(
    """
- Finanzas: ahorrar $300 este mes.
- Salud: entrenar 12 veces en el mes.
- Ajedrez: 300 minutos de práctica mensual.
"""
)
