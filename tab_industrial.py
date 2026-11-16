import streamlit as st
import pandas as pd
import numpy as np
from src.backend.api_client import obtener_datos_clima

def render_tab_industrial():
    st.header("Planta Industrial - Energía Renovable")
    
    # Obtener datos climáticos en tiempo real desde la API
    datos_clima = obtener_datos_clima()
    
    if datos_clima is not None and not datos_clima.empty:
        #se extraen valores instantaneos
        fecha_hora = datos_clima.loc[0, 'Fecha_Hora']
        irradiancia = datos_clima.loc[0, 'Irradiancia_Solar']
        temperatura = datos_clima.loc[0, 'Temperatura']
        viento = datos_clima.loc[0, 'Velocidad_Viento']

        st.caption(f"Última actualización: {fecha_hora}")
        
        # Métricas en columnas
        st.subheader("Métricas Climáticas en Tiempo Real")
        col1, col2, col3 = st.columns(3)
        col1.metric("Irradiancia Solar", f"{irradiancia:.2f} W/m²")
        col2.metric("Temperatura", f"{temperatura:.2f} °C")
        col3.metric("Velocidad del Viento", f"{viento:.2f} m/s")    

        st.divider()

        # tabla cruda
        with st.expander("Ver tabla de datos cruda"):
            st.dataframe(datos_clima, use_container_width=True)

        #gráfica temporal 24hs
        st.subheader("Gráfica de Generación Estimada (Prueba)")
        horas = [f"{i:2d}:00" for i in range(24)]
        curva_g = np.clip(np.sin(np.linspace(0, np.pi, 24)) * max(irradiancia, 300)*0.002, 0, None)
        df_grafica = pd.DataFrame({'Hora': horas, 'Potencia Estimada': curva_g}).set_index('Hora')  

        st.line_chart(df_grafica)
    else:
        st.error("No se pudieron obtener los datos de la API.")