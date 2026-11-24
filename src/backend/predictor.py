import joblib
import pandas as pd
import os

def predecir_potencia(datos_clima):
    # Buscamos la ruta absoluta de la carpeta donde vive este script (src/backend)
    current_dir = os.path.dirname(os.path.abspath(__file__))
    model_path = os.path.join(current_dir, "solar_model.pkl")
    
    # Si por alguna razón no está ahí, probamos en la raíz del proyecto
    if not os.path.exists(model_path):
        model_path = os.path.abspath(os.path.join(current_dir, "..", "..", "solar_model.pkl"))
    
    if not os.path.exists(model_path):
        # Último intento buscando en la ruta relativa simple
        model_path = "solar_model.pkl"

    if not os.path.exists(model_path):
        print(f"❌ ADVERTENCIA: No se pudo hallar 'solar_model.pkl'. Ruta probada: {model_path}")
        potencia_fallback = datos_clima.get('Irradiancia_Solar', pd.Series([0])) * 0.002
        return potencia_fallback.values if hasattr(potencia_fallback, 'values') else [potencia_fallback], False

    try:
        modelo = joblib.load(model_path)
        
        # Mapeo de columnas
        g_i = datos_clima['Irradiancia_Solar'] if 'Irradiancia_Solar' in datos_clima.columns else datos_clima['G(i)']
        t2m = datos_clima['Temperatura'] if 'Temperatura' in datos_clima.columns else datos_clima['T2m']
        ws10m = datos_clima['Velocidad_Viento'] if 'Velocidad_Viento' in datos_clima.columns else datos_clima['WS10m']

        X_pred = pd.DataFrame({
            'G(i)': g_i,
            'T2m': t2m,
            'WS10m': ws10m
        })
        
        prediccion = modelo.predict(X_pred)
        return prediccion, True
        
    except Exception as e:
        print(f"⚠️ ERROR AL CARGAR O USAR EL MODELO: {e}")
        import traceback
        traceback.print_exc()
        
        potencia_fallback = datos_clima.get('Irradiancia_Solar', pd.Series([0])) * 0.002
        return potencia_fallback.values if hasattr(potencia_fallback, 'values') else [potencia_fallback], False