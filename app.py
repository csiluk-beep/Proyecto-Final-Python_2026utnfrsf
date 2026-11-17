import streamlit as st
from tab_industrial import render_tab_industrial

titulo = "App Gemelo Digital - Energía Renovable"

st.set_page_config(page_title=titulo,
                   page_icon="⚡", 
                   layout="wide", 
                   initial_sidebar_state="expanded",
                   menu_items=None)

with st.sidebar:
    st.header("Configuración")
    planta = st.selectbox("Seleccionar Planta",
                          ["Planta Santa Fe", "Planta experimental UTN"])
    st.info(f"Ubicación Activa: {planta}")

st.title(titulo)

tab1, tab2 = st.tabs(['Planta Industrial', 'Maqueta'])

with tab1:
    render_tab_industrial(lat=-31.6333, lon=-60.7000, nombre_planta="Planta Santa Fe")

with tab2:
    st.info("Esta sección está en desarrollo. Próximamente se mostrarán datos de la maqueta experimental de la UTN.")
