import os
import joblib
import numpy as np
import streamlit as st

ruta_modelo = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "modelo_generacion.pkl")
carac = ["Irradiancia_Solar", "Temperatura", "Velocidad_Viento"]
pot_nom_MW = 10.0


@st.cache_resource
def cargar_modelo():
    try:
        return joblib.load(ruta_modelo)
    except Exception as e:
        print(f"No se pudo cargar el modelo: {e}")
        return None


def _estimacion_simple(df):
    irradiancia = df["Irradiancia_Solar"].clip(lower=0)
    perdida_temp = 1 - 0.004 * (df["Temperatura"] - 25).clip(lower=0)
    return (pot_nom_MW * irradiancia / 1000 * perdida_temp).to_numpy()


def predecir_potencia(df):
    modelo = cargar_modelo()
    if modelo is None:
        return _estimacion_simple(df), False
    try:
        y = modelo.predict(df[carac].to_numpy())
        return np.clip(y, 0, None), True
    except Exception as e:
        print(f"Falló la predicción del modelo: {e}")
        return _estimacion_simple(df), False
