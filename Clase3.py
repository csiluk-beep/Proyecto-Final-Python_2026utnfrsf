
import numpy as np
import matplotlib.pyplot as plt


V_pu = np.random.normal(loc=1.0, scale=0.05, size=500)

V_pu[0:5] = [0.70, 0.75, 0.80, 0.65, 0.72]
V_pu[495:500] = [1.30, 1.25, 1.20, 1.35, 1.28]
mascara_falla = ( V_pu < 0.9) | ( V_pu > 1.10)

tensiones_clamp = np . where ( V_pu < 0.90 , 0.90 , V_pu )
tensiones_clamp = np . where ( V_pu > 1.10 , 1.10 , tensiones_clamp )

# VISTA : Comparte memoria
vista = V_pu [0:10]
vista [5] = 2.0
print (' Original tras modificar vista :' , V_pu) 
# COPIA : Memoria independiente con . copy ()

copia = V_pu [0:10]. copy ()
copia [5] = 2.0
print (' Original tras modificar copia :' , V_pu) 


plt.plot(V_pu)
plt.plot(tensiones_clamp)
plt.title('Tensiones en p.u. con valores fuera de rango')
plt.xlabel('Muestras')
plt.ylabel('Tensión (p.u.)')
plt.legend(['Tensiones originales', 'Tensiones corregidas'])
plt.show()
