from __future__ import annotations

from datetime import date

import streamlit as st

from utils.db import init_db
from utils.repository import add_health_log, get_health_logs

st.set_page_config(page_title="Salud | Lock In OS", page_icon="🥗", layout="wide")
init_db()

st.title("🥗 Salud")

with st.form("health_form", clear_on_submit=True):
    c1, c2, c3 = st.columns(3)
    log_date = c1.date_input("Fecha", value=date.today())
    log_type = c2.selectbox("Tipo", ["nutricion", "ejercicio", "vitaminas", "sueno"])
    title = c3.text_input("Título", placeholder="Ej: Almuerzo, Pecho+triceps, Vit D")
    c4, c5 = st.columns(2)
    quantity = c4.number_input("Cantidad/Minutos", min_value=0.0, step=1.0)
    quality = c5.slider("Calidad (1-5)", 1, 5, 3)
    notes = st.text_area("Notas")
    if st.form_submit_button("Guardar registro"):
        add_health_log(str(log_date), log_type, title, float(quantity), int(quality), notes)
        st.success("Registro de salud guardado.")

st.subheader("Últimos 7 días")
logs = get_health_logs(7)
if logs.empty:
    st.info("No hay registros aún.")
else:
    st.dataframe(logs, use_container_width=True, hide_index=True)
