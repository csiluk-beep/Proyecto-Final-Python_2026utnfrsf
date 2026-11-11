<<<<<<< HEAD
import numpy as np
import matplotlib.pyplot as plt
# a)
n=500 # nro muestras
desv=0.05 # desv estandar
media=1 # media

# Generar tensiones aleatorias con distribución normal
tensiones = np.random.normal(media, desv, n)

idx_huecos = np.array([14, 37, 143, 210, 447])
tensiones[idx_huecos] = np.array([0.82, 0.79, 0.84, 0.74, 0.81])

idx_sobretensiones = np.array([7, 241, 392])
tensiones[idx_sobretensiones] = np.array([1.13, 1.16, 1.12])

# b) Mascara booleana: tensiones fuera de rango (V < 0.90 p.u. o V > 1.10 p.u.)
mascara_falla = (tensiones < 0.90) | (tensiones > 1.10)

orden_falla=np.nonzero(mascara_falla)
anomalias = tensiones[mascara_falla]
print('Valores anomalos:', anomalias)

# c)
V_limitado_min = np.where(tensiones < 0.90, 0.90, tensiones)
V_limitado_final = np.where(tensiones > 1.10, 1.10, V_limitado_min) #le agrego el limite superior y queda la limitada final

# d)

vista = V_limitado_final[0:5]
vista[0] = 2
print('Original tras modificar vista:', V_limitado_final[0:5]) # [99, ...] (cambia el primer valor)

copia = V_limitado_final[0:5].copy()
copia[0] = 5
print('Original tras modificar copia:', V_limitado_final[0:5]) # [99, ...] (sin cambios)

plt.plot(tensiones, label='Tensiones originales')
plt.plot(V_limitado_final, label='Tensiones limitadas')
plt.xlabel('Muestra')
plt.ylabel('Tensión (p.u.)')
plt.title('Análisis de Tensiones Eléctricas')
plt.legend()
=======
import numpy as np
import matplotlib.pyplot as plt
# a)
n=500 # nro muestras
desv=0.05 # desv estandar
media=1 # media

# Generar tensiones aleatorias con distribución normal
tensiones = np.random.normal(media, desv, n)

idx_huecos = np.array([14, 37, 143, 210, 447])
tensiones[idx_huecos] = np.array([0.82, 0.79, 0.84, 0.74, 0.81])

idx_sobretensiones = np.array([7, 241, 392])
tensiones[idx_sobretensiones] = np.array([1.13, 1.16, 1.12])

# b) Mascara booleana: tensiones fuera de rango (V < 0.90 p.u. o V > 1.10 p.u.)
mascara_falla = (tensiones < 0.90) | (tensiones > 1.10)

orden_falla=np.nonzero(mascara_falla)
anomalias = tensiones[mascara_falla]
print('Valores anomalos:', anomalias)

# c)
V_limitado_min = np.where(tensiones < 0.90, 0.90, tensiones)
V_limitado_final = np.where(tensiones > 1.10, 1.10, V_limitado_min) #le agrego el limite superior y queda la limitada final

# d)

vista = V_limitado_final[0:5]
vista[0] = 2
print('Original tras modificar vista:', V_limitado_final[0:5]) # [99, ...] (cambia el primer valor)

copia = V_limitado_final[0:5].copy()
copia[0] = 5
print('Original tras modificar copia:', V_limitado_final[0:5]) # [99, ...] (sin cambios)

plt.plot(tensiones, label='Tensiones originales')
plt.plot(V_limitado_final, label='Tensiones limitadas')
plt.xlabel('Muestra')
plt.ylabel('Tensión (p.u.)')
plt.title('Análisis de Tensiones Eléctricas')
plt.legend()
>>>>>>> 091011a152259d21ae624764b049cd584c8c87da
plt.show()  