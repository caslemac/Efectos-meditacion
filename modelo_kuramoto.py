import numpy as np

# ==========================================
# 1. MODELO DE KURAMOTO
# ==========================================

def kuramoto(theta, omega, K):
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
