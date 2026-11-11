import streamlit as st
from tab_industrial import render_tab_industrial

titulo = "App Gemelo Digital - Energía Renovable"

st.set_page_config(page_title=titulo,
                   page_icon="⚡", 
                   layout="wide", 
                   initial_sidebar_state="expanded",
                   menu_items=None)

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

tab1, tab2 = st.tabs(['Planta Industrial', 'Simulación'])

with tab1:
    render_tab_industrial(lat, lon, planta)

with tab2:
    st.info("Esta sección está en desarrollo. Próximamente: simulación de pérdidas y fallas del Gemelo Digital.")
