from __future__ import annotations

from datetime import date

import streamlit as st

from utils.db import init_db
from utils.repository import get_habits, upsert_habit

st.set_page_config(page_title="Hábitos | Lock In OS", page_icon="🧠", layout="wide")
init_db()

st.title("🧠 Hábitos & Focus")

TODAY = date.today().isoformat()
habits = [
    "Salir de casa/cuarto",
    "Ejercicio",
    "Vitaminas",
    "Ajedrez",
    "Lectura",
    "Dormir antes de hora meta",
]

existing = get_habits(TODAY)
completed = {row["name"]: bool(row["completed"]) for _, row in existing.iterrows()} if not existing.empty else {}

st.subheader("Top 3 MITs del día")
mit1 = st.text_input("MIT 1")
mit2 = st.text_input("MIT 2")
mit3 = st.text_input("MIT 3")

st.subheader("Checklist diario")
for habit in habits:
    default = completed.get(habit, False)
    value = st.checkbox(habit, value=default, key=f"focus_{habit}")
    if value != default:
        upsert_habit(TODAY, habit, value)

st.subheader("Ajedrez")
c1, c2 = st.columns(2)
c1.number_input("Minutos hoy", min_value=0, step=5)
c2.selectbox("Tipo", ["Táctica", "Partidas", "Estudio"])

st.subheader("Focus timer")
st.info("Para v1: usa sesiones 25/5 y marca en checklist. En v2 agregamos timer integrado.")
