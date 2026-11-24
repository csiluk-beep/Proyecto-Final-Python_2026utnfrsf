import sys
from pathlib import Path
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src" / "backend"))
sys.path.insert(0, str(ROOT / "src" / "frontend"))

from tab_industrial import render_tab_industrial
from tab_simulation import render_tab_simulation

titulo = "Monitoreo y Simulación de Generación Fotovoltaica"

st.set_page_config(
    page_title=titulo,
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items=None,
)

ubis = {
    "Planta Santa Fe": (-31.6167594, -60.6754396),
    "Planta experimental UTN": (-31.6333, -60.7000),
}

with st.sidebar:
    st.header("Configuración")
    planta = st.selectbox("Seleccionar Planta", list(ubis))
    lat, lon = ubis[planta]
    st.info(f"Ubicación Activa: {planta}")

st.title(titulo)

tab1, tab2 = st.tabs(["Pronóstico con IA", "Simulación de Fallas"])

with tab1:
    render_tab_industrial(lat=lat, lon=lon, nombre_planta=planta)

with tab2:
    render_tab_simulation(lat, lon, planta)