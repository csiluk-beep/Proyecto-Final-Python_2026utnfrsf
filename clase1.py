import math
import matplotlib.pyplot as plt
import cmath

Vl=13200.0
S=2500000.0
FP=0.85
phi=math.acos(FP)
w=2*math.pi*50
P=S*FP

v_f=Vl/math.sqrt(3)
i=S/(math.sqrt(3)*Vl)
i_fasor=cmath.rect(i, -phi)
v_fasor=cmath.rect(v_f, 0)
Z=v_fasor/i_fasor

S_compleja = 3 * v_fasor * i_fasor.conjugate()
P_MW = S_compleja.real / 1e6
Q_MVAr = S_compleja.imag / 1e6

t = [i * 0.04 / 999 for i in range(1000)]

v_t = [math.sqrt(2) * v_f * math.cos(w * x) for x in t]
i_t = [math.sqrt(2) * i * math.cos(w * x - phi) for x in t]
p_t = [v * i for v, i in zip(v_t, i_t)]

plt.figure(figsize=(8, 6))

# Subplot 1: Tensión e Intensidad
plt.subplot(2, 1, 1)
plt.plot(t, v_t, color='blue', label='v(t) [V]')
plt.ylabel('Tensión [V]')
plt.grid(True, linestyle=":")
plt.legend(loc='upper left')
plt.title('Subplot 1: Tensión e Intensidad')

# Doble eje Y sobre el Subplot 1 para la corriente
ax2 = plt.twinx()
ax2.plot(t, i_t, color='red', linestyle='--', label='i(t) [A]')
ax2.set_ylabel('Corriente [A]')
plt.legend(loc='upper right')

# Subplot 2: Potencia Instantánea
plt.subplot(2, 1, 2)
plt.plot(t, p_t, color='purple', label='p(t) [W]')
plt.xlabel('Tiempo [s]')
plt.ylabel('Potencia [W]')
plt.grid(True, linestyle=":")
plt.legend(loc='upper right')
plt.title('Subplot 2: Potencia Instantánea')

# Ajuste de márgenes y exportación
plt.tight_layout()
plt.savefig("graficos.png", dpi=300)
plt.savefig("graficos.pdf", format="pdf")

plt.show()