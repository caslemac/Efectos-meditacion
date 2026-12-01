
import numpy as np
import matplotlib.pyplot as plt

# ==========================================
# 1. MODELO DE KURAMOTO
# ==========================================

def kuramoto(theta, omega, K):
    # Forma equivalente del acoplamiento global
    z = np.mean(np.exp(1j * theta))

    return omega + K * np.imag(z * np.exp(-1j * theta))


# ==========================================
# 2. METODO RUNGE-KUTTA DE ORDEN 4
# ==========================================

def rk4(theta, omega, K, h):
    k1 = kuramoto(theta, omega, K)
    k2 = kuramoto(theta + h*k1/2, omega, K)
    k3 = kuramoto(theta + h*k2/2, omega, K)
    k4 = kuramoto(theta + h*k3, omega, K)

    return theta + (h/6)*(k1 + 2*k2 + 2*k3 + k4)


# ==========================================
# 3. PARAMETROS GENERALES
# ==========================================

N = 30
h = 0.0005
T = 5

tiempos = np.arange(0, T + h/2, h)

rng = np.random.default_rng(42)

theta0 = rng.uniform(0, 2*np.pi, N)
u = rng.uniform(0, 1, N)


# ==========================================
# 4. FRECUENCIAS NATURALES
# ==========================================

# Distribucion generica de frecuencias
# (no representa un estado cerebral)

frecuencias = 8 + (12 - 8)*u
omega = 2*np.pi*frecuencias


# ==========================================
# 5. SIMULACION CON RK4
# ==========================================

def simular(omega, K):
    fases = np.zeros((len(tiempos), N))
    fases[0] = theta0

    for i in range(1, len(tiempos)):
        fases[i] = rk4(fases[i-1], omega, K, h)

    return fases


# ==========================================
# 6. PARAMETRO DE ORDEN
# ==========================================

def sincronizacion(fases):
    return np.abs(np.mean(np.exp(1j*fases), axis=1))


# ==========================================
# 7. SINCRONIZACION CON K FIJO
# ==========================================

K = 10

plt.figure(figsize=(10, 6))

fases = simular(omega, K)
r = sincronizacion(fases)

promedio = np.mean(r)

print(f"Sincronizacion promedio = {promedio:.4f}")

plt.plot(tiempos, r, label=f"K = {K}")

plt.xlabel("Tiempo (s)")
plt.ylabel("Parametro de orden r(t)")
plt.title("Sincronizacion de los osciladores")
plt.ylim(0, 1.05)
plt.legend()
plt.grid(True)
plt.tight_layout()

plt.savefig("grafica_1_tiempo.png", dpi=300)
plt.close()


# ==========================================
# 8. COMPARACION VARIANDO K
# ==========================================

valores_K = np.linspace(0, 120, 25)

promedios = []

plt.figure(figsize=(10, 6))

for Ktemp in valores_K:

    fases = simular(omega, Ktemp)
    r = sincronizacion(fases)

    # Promedio durante el ultimo segundo
    promedio = np.mean(r[tiempos >= T - 1])

    promedios.append(promedio)

plt.plot(
    valores_K,
    promedios,
    marker="o",
    label="Osciladores"
)

plt.xlabel("Acoplamiento K (rad/s)")
plt.ylabel("Sincronizacion promedio final")
plt.title("Sincronizacion en funcion de K")
plt.ylim(0, 1.05)
plt.legend()
plt.grid(True)
plt.tight_layout()

plt.savefig("grafica_2_acoplamiento.png", dpi=300)
plt.close()

print("Segunda gráfica guardada correctamente")

