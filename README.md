# Lock In OS (Streamlit)

App personal para rutina diaria con foco en finanzas, salud, hábitos y pendientes.

## Ejecutar localmente

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Estructura

- `app.py`: dashboard principal.
- `pages/01_Finanzas.py`: módulo financiero (resumen, transacciones, presupuesto, reportes).
- `pages/02_Salud.py`: registros de salud.
- `pages/03_Habitos_y_Focus.py`: hábitos diarios y foco.
- `pages/04_Pendientes_y_Milestones.py`: tareas y milestones.
- `pages/05_Review.py`: revisión semanal/mensual.
- `utils/db.py`: inicialización de SQLite.
- `utils/repository.py`: consultas y operaciones de datos.

La base de datos se crea automáticamente en `data/life_os.db`.
