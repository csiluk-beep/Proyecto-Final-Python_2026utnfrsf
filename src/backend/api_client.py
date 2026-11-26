import logging
from datetime import timedelta
from zoneinfo import ZoneInfo
import numpy as np
import pandas as pd
import requests

logger = logging.getLogger(__name__)
TZ_SANTA_FE = ZoneInfo("America/Argentina/Buenos_Aires")


def _ahora_santa_fe() -> pd.Timestamp:
    """Devuelve la hora actual en Santa Fe, Argentina (UTC-3) sin offset para compatibilidad con Pandas."""
    return pd.Timestamp.now(tz=TZ_SANTA_FE).tz_localize(None)


def _generar_perfil_sintetico_horario(fechas: pd.DatetimeIndex) -> pd.DataFrame:
    """Genera un perfil meteorológico diurno realista (6:00 a 19:00) para modo fallback."""
    horas = fechas.hour + fechas.minute / 60.0

    # Irradiancia: campana sinusoidal entre las 6:00 y las 19:00 (pico ~850 W/m²)
    fase_solar = np.clip((horas - 6.0) / 13.0, 0.0, 1.0)
    irradiancia = np.where(
        (horas >= 6.0) & (horas <= 19.0),
        850.0 * np.sin(np.pi * fase_solar),
        0.0,
    )

    # Temperatura: mínimo ~18 °C a las 6:00, máximo ~30 °C a las 15:00
    temperatura = 24.0 + 6.0 * np.sin(np.pi * (horas - 9.0) / 12.0)

    # Humedad inversa a la temperatura y viento suave variable
    humedad = np.clip(65.0 - 20.0 * np.sin(np.pi * (horas - 9.0) / 12.0), 30.0, 90.0)
    viento = np.round(3.0 + 1.2 * np.cos(np.pi * horas / 12.0), 1)

    return pd.DataFrame({
        "Fecha_Hora": fechas,
        "Temperatura": np.round(temperatura, 1),
        "Humedad": np.round(humedad, 1),
        "Irradiancia_Solar": np.round(irradiancia, 1),
        "Velocidad_Viento": np.clip(viento, 0.5, None),
    })


def _limpiar_dataframe_clima(df: pd.DataFrame) -> pd.DataFrame:
    """Asegura tipos numéricos y rellena posibles valores nulos de la API."""
    cols_numericas = ["Temperatura", "Humedad", "Irradiancia_Solar", "Velocidad_Viento"]
    for col in cols_numericas:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").ffill().bfill().fillna(0.0)
    df["Irradiancia_Solar"] = df["Irradiancia_Solar"].clip(lower=0.0)
    df["Velocidad_Viento"] = df["Velocidad_Viento"].clip(lower=0.0)
    return df


def obtener_datos_clima(
    lat: float = -31.6167594, lon: float = -60.6754396, timeout: int = 8
) -> pd.DataFrame:
    """
    Obtiene datos meteorológicos en tiempo real desde la API pública de Open-Meteo
    en horario local de Santa Fe, Argentina. Incluye fallback automático ante fallas.
    """
    url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        f"&current=temperature_2m,relative_humidity_2m,apparent_temperature,"
        f"precipitation,weather_code,wind_speed_10m,shortwave_radiation"
        f"&timezone=America%2FArgentina%2FBuenos_Aires"
    )

    try:
        response = requests.get(url, timeout=timeout)
        response.raise_for_status()
        data = response.json()
        current = data.get("current")

        if current and "time" in current:
            df = pd.DataFrame([{
                "Fecha_Hora": pd.to_datetime(current.get("time")),
                "Temperatura": current.get("temperature_2m"),
                "Humedad": current.get("relative_humidity_2m"),
                "Irradiancia_Solar": current.get("shortwave_radiation"),
                "Velocidad_Viento": current.get("wind_speed_10m"),
            }])
            return _limpiar_dataframe_clima(df)

    except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as e:
        logger.warning(f"Falla de conexión/timeout en Open-Meteo (actual): {e}. Usando fallback.")
    except (requests.exceptions.HTTPError, requests.exceptions.RequestException, ValueError, KeyError) as e:
        logger.warning(f"Respuesta inválida de Open-Meteo (actual): {e}. Usando fallback.")

    ahora = pd.DatetimeIndex([_ahora_santa_fe().floor("min")])
    return _generar_perfil_sintetico_horario(ahora)


def obtener_pronostico(
    lat: float = -31.6333, lon: float = -60.7, timeout: int = 8
) -> tuple[pd.DataFrame, str]:
    """
    Obtiene el historial reciente (-12h) y el pronóstico (+24h) de variables climáticas
    en horario local de Santa Fe, Argentina. Devuelve (DataFrame, origen).
    """
    url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        f"&hourly=temperature_2m,relative_humidity_2m,wind_speed_10m,shortwave_radiation"
        f"&past_hours=12&forecast_hours=24"
        f"&timezone=America%2FArgentina%2FBuenos_Aires"
    )

    try:
        response = requests.get(url, timeout=timeout)
        response.raise_for_status()
        data = response.json()
        hourly = data.get("hourly")

        if hourly and hourly.get("time"):
            df = pd.DataFrame({
                "Fecha_Hora": pd.to_datetime(hourly.get("time")),
                "Temperatura": hourly.get("temperature_2m"),
                "Humedad": hourly.get("relative_humidity_2m"),
                "Irradiancia_Solar": hourly.get("shortwave_radiation"),
                "Velocidad_Viento": hourly.get("wind_speed_10m"),
            })
            if not df.empty:
                return _limpiar_dataframe_clima(df), "api"

    except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as e:
        logger.warning(f"Falla de conexión/timeout en Open-Meteo (pronóstico): {e}. Usando fallback.")
    except (requests.exceptions.HTTPError, requests.exceptions.RequestException, ValueError, KeyError) as e:
        logger.warning(f"Respuesta inválida de Open-Meteo (pronóstico): {e}. Usando fallback.")

    inicio = _ahora_santa_fe().floor("h") - timedelta(hours=12)
    fechas = pd.date_range(start=inicio, periods=36, freq="h")
    return _generar_perfil_sintetico_horario(fechas), "sintetico"


if __name__ == "__main__":
    df_act = obtener_datos_clima()
    assert len(df_act) == 1 and not df_act.isna().any().any()

    df_pron, origen = obtener_pronostico()
    assert len(df_pron) == 36 and origen in ("api", "sintetico")

    df_fb, origen_fb = obtener_pronostico(timeout=0.0001)
    assert origen_fb == "sintetico" and len(df_fb) == 36
    assert (df_fb["Irradiancia_Solar"] >= 0).all()

    print(f"Tests de api_client.py OK | Hora Santa Fe: {df_act['Fecha_Hora'].iloc[0]}")