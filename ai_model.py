import pandas as pd
import joblib  # Para guardar el modelo al final, como pide el TP
from sklearn.ensemble import RandomForestRegressor  # El algoritmo de Machine Learning
from sklearn.model_selection import train_test_split  # Para tomarle examen a la IA

# Cargamos el CSV salteando las primeras 16 filas de texto introductorio
df = pd.read_csv("Proyecto Integrador/data/dataset_UTNFRSF.csv", skiprows=10)

print(df.head())
