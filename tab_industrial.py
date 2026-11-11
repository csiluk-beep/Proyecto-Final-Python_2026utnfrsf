import numpy as np
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
from api_client import obtener_datos_clima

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
        st.subheader("Gráfica de Generación Estimada - Historial")
        ahora = pd.to_datetime(fecha_hora)
        tiempos = pd.date_range(start=ahora - pd.Timedelta(hours=12), periods=37, freq='h')
        
        base_val = max(irradiancia, 300) * 0.002

        potencias = []
        for t in tiempos:
            h = t.hour
            if 6 <= h <= 18:
                val = np.sin(np.pi*(h-6)/12) * base_val
            else:
                val = 0.0
            potencias.append(max(val,0.0))

        df_grafica = pd.DataFrame({'Tiempo': tiempos, 'Potencia_Generada': potencias})
        df_hist = df_grafica[df_grafica['Tiempo'] <= ahora]
        df_pred = df_grafica[df_grafica['Tiempo'] >= ahora]

        fig = go.Figure()
        #Historial
        fig.add_trace(go.Scatter(x=df_hist['Tiempo'], y=df_hist['Potencia_Generada'], mode='lines+markers', name='Historial 12hs'))
        fig.add_trace(go.Scatter(x=df_pred['Tiempo'], y=df_pred['Potencia_Generada'], mode='lines+markers', name='Predicción 24hs'))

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
            yaxis_title="Potencia Generada (kWh)",
            template="plotly_white")
        st.plotly_chart(fig, width="stretch")
    else:
        st.error("No se pudieron obtener los datos de la API.")