import pandas as pd
import joblib  # Para guardar el modelo al final, como pide el TP
<<<<<<< HEAD
from sklearn.ensemble import RandomForestRegressor  # El algoritmo de Machine Learning
from sklearn.model_selection import train_test_split  # Para tomarle examen a la IA

# Cargamos el CSV salteando las primeras 16 filas de texto introductorio
df = pd.read_csv("Proyecto Integrador/data/dataset_UTNFRSF.csv", skiprows=10)

print(df.head())
=======
import os
from sklearn.ensemble import RandomForestRegressor  # El algoritmo de Machine Learning
from sklearn.model_selection import train_test_split  # Para tomarle examen a la IA

# Construimos la ruta absoluta basada en dónde está el script actual
current_dir = os.path.dirname(os.path.abspath(__file__))
csv_path = os.path.join(current_dir, "..", "..", "data", "dataset_UTNFRSF.csv")

df = pd.read_csv(csv_path, skiprows=10)

print(df.head())
# 1. Revisamos si hay valores nulos en el dataset
print("Valores nulos por columna:")
print(df.isnull().sum())

# 2. Limpiamos los nulos si los hubiera
df = df.dropna()

# 3. Definimos las entradas (X) y lo que queremos predecir (y)
# 'P' es la potencia fotovoltaica. Usamos radiación G(i) y temperatura T2m como features principales.
X = df[['G(i)', 'T2m', 'WS10m']]
y = df['P']


# 4. Separamos los datos para entrenar (80%) y para tomar examen/evaluar (20%)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 5. Creamos el modelo de Bosque Aleatorio (Random Forest)
print("Entrenando el modelo de Machine Learning... (puede tardar unos segundos)")
modelo = RandomForestRegressor(n_estimators=50, random_state=42)

# 6. Entrenamos la IA con los datos de entrenamiento
modelo.fit(X_train, y_train)

# 7. Evaluamos qué tan bien aprendió (Score R² cercano a 1.0 es ideal)
score = modelo.score(X_test, y_test)
print(f"¡Modelo entrenado con éxito! Precisión (Score R²): {score:.4f}")

# 8. Nos aseguramos de que la carpeta exista y guardamos el modelo
output_dir = "src/backend"
os.makedirs(output_dir, exist_ok=True)

model_path = os.path.join(output_dir, "solar_model.pkl")
joblib.dump(modelo, model_path)
print(f"Modelo guardado exitosamente en: {model_path}")
>>>>>>> bc8058b (Reorganización de carpetas: data y src/backend con modelo de ML integrado)
