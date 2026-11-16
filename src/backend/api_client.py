<<<<<<< HEAD
import requests
import pandas as pd

def obtener_datos_clima():
    """
    Consulta la API de Open-Meteo para la ubicación de Santa Fe 📍
    y devuelve un DataFrame de pandas con las variables climáticas requeridas.
    """
    # Coordenadas exactas de la planta solar (Santa Fe) 📍
    lat = -31.6167594
    lon = -60.6754396
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,wind_speed_10m,shortwave_radiation"
    
    try:
        # Petición a la API con tiempo límite de 5 segundos ⏳
        respuesta = requests.get(url, timeout=5)
        respuesta.raise_for_status()  # Verifica que la respuesta sea exitosa (HTTP 200)
        data_json = respuesta.json()  # Decodifica la respuesta JSON 📄
        
        # Convertimos los datos actuales a un DataFrame de pandas 📊
        df = pd.DataFrame([data_json['current']])
        
        # Seleccionamos y renombramos las columnas obligatorias 🛠️
        df_limpio = df[['time', 'shortwave_radiation', 'temperature_2m', 'wind_speed_10m']].copy()
        df_limpio.columns = ['Fecha_Hora', 'Irradiancia_Solar', 'Temperatura', 'Velocidad_Viento']
        
        return df_limpio

    except requests.exceptions.RequestException as e:
        print(f"Error de conexión con la API: {e}")
        return None

# Bloque de prueba local 🧪 (solo se ejecuta al correr api_client.py directamente)
if __name__ == "__main__":
    datos = obtener_datos_clima()
    if datos is not None:
        print("--- Datos en tiempo real para Santa Fe ---")
        print(datos)
    else:
        print("No se pudieron obtener los datos de la API.")
=======
import pandas as pd
import requests
from datetime import datetime, timedelta

def obtener_datos_clima(lat=-31.6167594, lon=-60.6754396):
    """
    Obtiene datos meteorológicos en tiempo real desde la API pública de Open-Meteo.
    """
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m,shortwave_radiation"
    
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            current = data.get('current', {})
            
            df = pd.DataFrame([{
                'Fecha_Hora': pd.to_datetime(current.get('time')),
                'Temperatura': current.get('temperature_2m'),
                'Humedad': current.get('relative_humidity_2m'),
                'Irradiancia_Solar': current.get('shortwave_radiation', 0.0),
                'Velocidad_Viento': current.get('wind_speed_10m')
            }])
            return df
    except Exception as e:
        print(f"Error al conectar con la API de clima: {e}")
        
    # Datos sintéticos de respaldo si falla la red
    return pd.DataFrame([{
        'Fecha_Hora': pd.Timestamp.now(),
        'Temperatura': 25.0,
        'Humedad': 50.0,
        'Irradiancia_Solar': 600.0,
        'Velocidad_Viento': 3.5
    }])

def obtener_pronostico(lat=-31.6333, lon=-60.7):
    """
    Obtiene el historial reciente y el pronóstico de 24 horas de irradiancia y variables climáticas.
    Devuelve un DataFrame y el origen ('api' o 'sintetico').
    """
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&hourly=temperature_2m,relative_humidity_2m,wind_speed_10m,shortwave_radiation&past_hours=12&forecast_hours=24"
    
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            hourly = data.get('hourly', {})
            
            df = pd.DataFrame({
                'Fecha_Hora': pd.to_datetime(hourly.get('time')),
                'Temperatura': hourly.get('temperature_2m'),
                'Humedad': hourly.get('relative_humidity_2m'),
                'Irradiancia_Solar': hourly.get('shortwave_radiation'),
                'Velocidad_Viento': hourly.get('wind_speed_10m')
            })
            return df, "api"
    except Exception as e:
        print(f"Error al obtener pronóstico: {e}")
        
    # Fallback sintético si falla
    fechas = [pd.Timestamp.now().floor('h') + timedelta(hours=i) for i in range(-12, 24)]
    df_sintetico = pd.DataFrame({
        'Fecha_Hora': fechas,
        'Temperatura': [22.0] * len(fechas),
        'Humedad': [50.0] * len(fechas),
        'Irradiancia_Solar': [max(0, 800 * (1 - abs(i)/12)) for i in range(-12, 24)],
        'Velocidad_Viento': [3.0] * len(fechas)
    })
    return df_sintetico, "sintetico"
>>>>>>> bc8058b (Reorganización de carpetas: data y src/backend con modelo de ML integrado)
