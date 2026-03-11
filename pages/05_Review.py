from __future__ import annotations

import streamlit as st

st.set_page_config(page_title="Review | Lock In OS", page_icon="📈", layout="wide")

st.title("📈 Review Semanal/Mensual")

weekly, monthly = st.tabs(["Semanal", "Mensual"])

with weekly:
    st.subheader("Reflexión semanal")
    st.text_area("¿Qué salió bien?")
    st.text_area("¿Qué falló y por qué?")
    st.text_area("Top 3 ajustes para la próxima semana")

with monthly:
    st.subheader("Cierre mensual")
    st.text_area("Resumen financiero")
    st.text_area("Cumplimiento de hábitos")
    st.text_area("Objetivos logrados/no logrados")
    st.button("Generar plan del próximo mes")
