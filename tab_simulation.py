from zoneinfo import ZoneInfo
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from api_client import obtener_pronostico
from predictor import predecir_potencia

TZ_SANTA_FE = ZoneInfo("America/Argentina/Buenos_Aires")
EVENTOS = ["Ninguno", "Sombreado parcial", "Mantenimiento (planta detenida)"]
UMBRAL_ALERTA = 0.80          # Alerta si simulada < 80% de teórica
IRRADIANCIA_FAVORABLE = 400   # W/m² (por debajo de eso, el clima explica la baja)


@st.cache_data(ttl=300)
def pronostico(lat, lon):
    return obtener_pronostico(lat, lon)


def simular_local(df, params):
    out = df.copy()
    p = out["Potencia_MW"].to_numpy(dtype=float)

    # Pérdidas permanentes: suciedad e inversor
    p = p * (1 - params["soiling_pct"] / 100) * (params["eficiencia_inversor_pct"] / 100)

    # Ruido (semilla fija para que el gráfico no parpadee)
    if params["ruido_pct"] > 0:
        rng = np.random.default_rng(42)
        p = p * (1 + rng.normal(0, params["ruido_pct"] / 100, len(p)))

    # Evento en una ventana de horas desde "ahora"
    horas = np.arange(len(out))
    ini, fin = params["ventana_horas"]
    en_ventana = (horas >= ini) & (horas <= fin)
    if params["evento"] == "Sombreado parcial":
        p = np.where(en_ventana, p * (1 - params["severidad_pct"] / 100), p)
    elif params["evento"] == "Mantenimiento (planta detenida)":
        p = np.where(en_ventana, 0.0, p)

    out["Potencia_Simulada_MW"] = np.clip(p, 0, None)
    return out


try:
    from plant_simulator import simular_telemetria
    SIMULADOR = "plant_simulator.py"
except ImportError:
    simular_telemetria = simular_local
    SIMULADOR = "simulador de respaldo local"


def datos_teoricos(lat, lon):
    df, origen = pronostico(lat, lon)
    df = df.copy()
    df["Potencia_MW"], _ = predecir_potencia(df)
    df = df.rename(columns={"Fecha_Hora": "Tiempo"})
    ahora = pd.Timestamp.now(tz=TZ_SANTA_FE).tz_localize(None).floor("h")
    futuro = df[df["Tiempo"] >= ahora].reset_index(drop=True)
    return futuro, origen


def controles(max_horas: int = 24):
    st.subheader("Parámetros de simulación")
    soiling = st.slider("Suciedad en paneles (%)", 0, 30, 0)
    inversor = st.slider("Eficiencia del inversor (%)", 90, 100, 97)
    ruido_on = st.toggle("Ruido estocástico en la generación")
    ruido = st.slider("Intensidad del ruido (%)", 1, 15, 5, disabled=not ruido_on)
    evento = st.selectbox("Evento / falla", EVENTOS)

    ventana, severidad = (0, 0), 0
    if evento != "Ninguno":
        fin_default = min(12, max_horas)
        ini_default = min(6, fin_default)
        ventana = st.slider(
            "Ventana del evento (horas desde ahora)",
            0,
            max_horas,
            (ini_default, fin_default),
        )
        if evento == "Sombreado parcial":
            severidad = st.slider("Pérdida por sombreado (%)", 10, 90, 40)

    return {
        "soiling_pct": soiling,
        "eficiencia_inversor_pct": inversor,
        "ruido_pct": ruido if ruido_on else 0,
        "evento": evento,
        "ventana_horas": ventana,
        "severidad_pct": severidad,
    }


def grafico(df, params):
    hover = "%{x|%d/%m %H:%M}<br>%{y:.2f} MW<extra></extra>"
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["Tiempo"],
        y=df["Potencia_MW"],
        mode="lines+markers",
        name="Teórica (IA/API)",
        hovertemplate=hover,
    ))
    fig.add_trace(go.Scatter(
        x=df["Tiempo"],
        y=df["Potencia_Simulada_MW"],
        mode="lines+markers",
        name="Simulada (con pérdidas/fallas)",
        line=dict(color="crimson"),
        fill="tonexty",
        fillcolor="rgba(220, 20, 60, 0.15)",
        hovertemplate=hover,
    ))

    if params["evento"] != "Ninguno" and not df.empty:
        ini, fin = params["ventana_horas"]
        ini = min(ini, len(df) - 1)
        fin = min(fin, len(df) - 1)
        fig.add_vrect(
            x0=df["Tiempo"].iloc[ini],
            x1=df["Tiempo"].iloc[fin],
            fillcolor="orange",
            opacity=0.15,
            line_width=0,
        )

    fig.update_layout(
        title="Generación teórica vs. simulada - próximas 24 h",
        xaxis_title="Tiempo (Hora Local Santa Fe)",
        yaxis_title="Potencia (MW)",
        template="plotly_white",
        hovermode="x unified",
    )
    return fig


def evaluar_local(df, umbral=UMBRAL_ALERTA):
    favorables = df[
        (df["Irradiancia_Solar"] >= IRRADIANCIA_FAVORABLE) & (df["Potencia_MW"] > 0)
    ].copy()
    if favorables.empty:
        return []
    favorables["Rendimiento"] = favorables["Potencia_Simulada_MW"] / favorables["Potencia_MW"]
    bajas = favorables[favorables["Rendimiento"] < umbral]
    if bajas.empty:
        return []
    peor = bajas["Rendimiento"].min()
    primera = bajas["Tiempo"].iloc[0].strftime("%d/%m %H:%M")
    nivel = "crítica" if peor < 0.5 else "advertencia"
    mensaje = (
        f"Posible falla o degradación detectada: {len(bajas)} h con rendimiento "
        f"por debajo del {umbral:.0%} en buenas condiciones climáticas "
        f"(peor caso {peor:.0%}, desde {primera})."
    )
    return [(nivel, mensaje)]


try:
    from plant_simulator import evaluar_rendimiento
except ImportError:
    evaluar_rendimiento = evaluar_local


def mostrar_alertas(df_sim):
    alertas = evaluar_rendimiento(df_sim)
    if not alertas:
        st.success("Operación normal: el rendimiento está dentro de lo esperado.")
    else:
        for nivel, mensaje in alertas:
            if nivel == "crítica":
                st.error(mensaje)
            else:
                st.warning(mensaje)


def render_tab_simulation(lat, lon, nombre_planta):
    st.header(f"Simulación y Pruebas - {nombre_planta}")

    df, origen = datos_teoricos(lat, lon)
    if df.empty:
        st.error("No hay datos de pronóstico disponibles.")
        return
    if origen == "sintetico":
        st.warning("No se pudo consultar el pronóstico: se usan datos sintéticos de respaldo.")

    col_ctrl, col_graf = st.columns([1, 3])
    with col_ctrl:
        params = controles(max_horas=max(1, len(df) - 1))

    df_sim = simular_telemetria(df, params)

    teorica = df_sim["Potencia_MW"].sum()
    simulada = df_sim["Potencia_Simulada_MW"].sum()
    perdida = teorica - simulada
    perdida_pct = perdida / teorica * 100 if teorica > 0 else 0.0

    with col_graf:
        mostrar_alertas(df_sim)
        m1, m2, m3 = st.columns(3)
        m1.metric("Energía teórica 24 h", f"{teorica:.2f} MWh")
        m2.metric("Energía simulada 24 h", f"{simulada:.2f} MWh", delta=f"{-perdida:.2f} MWh")
        m3.metric("Pérdida", f"{perdida_pct:.1f} %")
        st.plotly_chart(grafico(df_sim, params), use_container_width=True)
        st.caption(f"Simulador en uso: {SIMULADOR}")

        with st.expander("Ver tabla de datos"):
            st.dataframe(df_sim, use_container_width=True)