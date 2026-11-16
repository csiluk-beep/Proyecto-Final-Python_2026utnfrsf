<<<<<<< HEAD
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
=======
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
from src.backend.api_client import obtener_datos_clima, obtener_pronostico
from src.backend.predictor import predecir_potencia

@st.cache_data(ttl=300)
def clima(lat, lon):
    return obtener_datos_clima(lat, lon)

@st.cache_data(ttl=300)
def pronostico(lat, lon):
    return obtener_pronostico(lat, lon)

def render_tab_industrial(lat, lon, nombre_planta):
    st.header(f"{nombre_planta} - Energía Renovable")
    
    # Obtener datos climáticos en tiempo real desde la API
    datos_clima = clima(lat, lon)
    
    if datos_clima is not None and not datos_clima.empty:
        # Se extraen valores instantáneos
        fecha_hora = datos_clima.loc[0, 'Fecha_Hora']
        irradiancia = datos_clima.loc[0, 'Irradiancia_Solar']
        temperatura = datos_clima.loc[0, 'Temperatura']
        viento = datos_clima.loc[0, 'Velocidad_Viento']
        potencia_ahora, usa_ia = predecir_potencia(datos_clima)

        st.caption(f"Última actualización: {fecha_hora}")
        
        # Métricas en columnas
        st.subheader("Métricas Climáticas en Tiempo Real")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Irradiancia Solar", f"{irradiancia:.2f} W/m²")
        col2.metric("Temperatura", f"{temperatura:.2f} °C")
        col3.metric("Velocidad del Viento", f"{viento:.2f} m/s")    
        col4.metric("Potencia estimada", f"{potencia_ahora[0]:.2f} MW")

        if not usa_ia:
            st.warning("Modelo de IA no disponible: se usa una estimación simplificada.")
        st.divider()

        # Tabla cruda
        with st.expander("Ver tabla de datos cruda"):
            st.dataframe(datos_clima, use_container_width=True)

        # Gráfica temporal 24hs
        st.subheader("Gráfica de Generación Estimada - Historial y Pronóstico")

        df, origen = pronostico(lat, lon)
        if origen == "sintetico":
            st.warning("No se pudo consultar el pronóstico: se muestran datos sintéticos de respaldo.")

        df = df.copy()
        df["Potencia_MW"], _ = predecir_potencia(df)

        ahora = pd.to_datetime(fecha_hora).floor("h")
        df_hist = df[df["Fecha_Hora"] <= ahora]
        df_pred = df[df["Fecha_Hora"] >= ahora]

        hover = "%{x|%d/%m %H:%M}<br>%{y:.2f} MW<extra></extra>"

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=df_hist['Fecha_Hora'], y=df_hist['Potencia_MW'],
                                 mode='lines+markers', name='Historial 12hs',
                                 hovertemplate=hover))
        fig.add_trace(go.Scatter(x=df_pred['Fecha_Hora'], y=df_pred['Potencia_MW'],
                                 mode='lines+markers', name='Predicción 24hs',
                                 line=dict(dash="dash"), hovertemplate=hover))
    
        fig.add_vline(x=ahora, line_width=2, line_dash="dot", line_color="red")
        
        fig.add_annotation(
            x=ahora,
            y=1,
            yref="paper",
            text="<b>Ahora</b>",
            showarrow=False,
            xanchor="left",
            yanchor="top",
            font=dict(color="red")
        )

        fig.update_layout(
            title="Curva de Generación Energética - Historial y Pronóstico",
            xaxis_title="Tiempo",
            yaxis_title="Potencia Generada (MW)",
            template="plotly_white")
        st.plotly_chart(fig, use_container_width=True)
    else:
>>>>>>> bc8058b (Reorganización de carpetas: data y src/backend con modelo de ML integrado)
        st.error("No se pudieron obtener los datos de la API.")