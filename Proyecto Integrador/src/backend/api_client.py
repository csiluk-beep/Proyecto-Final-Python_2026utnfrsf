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