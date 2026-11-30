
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
# 4. ESCENARIOS CEREBRALES
# ==========================================

rangos = {
    "Meditacion": (8, 12),
    "Estres": (23, 30),
    "Ansiedad": (13, 30),
    "Esfuerzo cognitivo": (4, 7)
}

escenarios = {}

for nombre, (f_min, f_max) in rangos.items():

    frecuencias = f_min + (f_max - f_min)*u
    omega = 2*np.pi*frecuencias

    escenarios[nombre] = omega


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
# 7. COMPARACION CON K FIJO
# ==========================================

K = 10

plt.figure(figsize=(10, 6))

for nombre, omega in escenarios.items():

    fases = simular(omega, K)
    r = sincronizacion(fases)

    promedio = np.mean(r)

    print(
        f"{nombre}: "
        f"sincronizacion promedio = {promedio:.4f}"
    )

    plt.plot(tiempos, r, label=nombre)

plt.xlabel("Tiempo (s)")
plt.ylabel("Parametro de orden r(t)")
plt.title("Sincronizacion de los cuatro escenarios")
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

# Guardar resultados para la animacion
curvas_K = {}

plt.figure(figsize=(10, 6))

for nombre, omega in escenarios.items():

    promedios = []

    for Ktemp in valores_K:

        fases = simular(omega, Ktemp)
        r = sincronizacion(fases)

        # Promedio durante el ultimo segundo
        promedio = np.mean(r[tiempos >= T - 1])

        promedios.append(promedio)

    # IMPORTANTE: guardar la curva
    curvas_K[nombre] = promedios

    plt.plot(
        valores_K,
        promedios,
        marker="o",
        label=nombre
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


# ==========================================
# 9. ANIMACION CON GRAFICAS A LA DERECHA
# ==========================================

from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.gridspec import GridSpec

# K para la animacion
K_anim = 30

# Simular nuevamente para la animacion con K_anim
resultados_anim = {}
curvas_anim = {}

for nombre, omega in escenarios.items():
    fases = simular(omega, K_anim)
    r = sincronizacion(fases)

    resultados_anim[nombre] = fases
    curvas_anim[nombre] = r

nombres = list(escenarios.keys())
colores = {
    "Meditacion": "blue",
    "Estres": "orange",
    "Ansiedad": "green",
    "Esfuerzo cognitivo": "red"
}

# Tomar menos frames para que el GIF no sea enorme
indices = np.linspace(0, len(tiempos) - 1, 200, dtype=int)

# Figura grande
fig = plt.figure(figsize=(16, 9))
gs = GridSpec(2, 4, figure=fig, width_ratios=[1, 1, 1.35, 1.35])

# ---- Subplots de animacion (izquierda: 2x2)
ax_anim_1 = fig.add_subplot(gs[0, 0])
ax_anim_2 = fig.add_subplot(gs[0, 1])
ax_anim_3 = fig.add_subplot(gs[1, 0])
ax_anim_4 = fig.add_subplot(gs[1, 1])

axes_anim = [ax_anim_1, ax_anim_2, ax_anim_3, ax_anim_4]

# ---- Subplots de graficas (derecha)
ax_rt = fig.add_subplot(gs[0, 2:])
ax_k = fig.add_subplot(gs[1, 2:])

# Elementos animados
puntos = {}
vectores = {}
textos_r = {}

# Configurar subplots de los osciladores
for ax, nombre in zip(axes_anim, nombres):

    circulo = plt.Circle((0, 0), 1, fill=False, color="gray", lw=1.5)
    ax.add_patch(circulo)

    ax.set_xlim(-1.2, 1.2)
    ax.set_ylim(-1.2, 1.2)
    ax.set_aspect("equal")
    ax.set_title(nombre, fontsize=11)
    ax.axis("off")

    color = colores[nombre]

    p, = ax.plot([], [], "o", color=color, markersize=5)
    v, = ax.plot([], [], "-", color="black", lw=2)
    txt = ax.text(0, -1.15, "", ha="center", fontsize=10)

    puntos[nombre] = p
    vectores[nombre] = v
    textos_r[nombre] = txt

# ==========================================
# Grafica 1: r(t) para K_anim
# ==========================================

for nombre in nombres:
    ax_rt.plot(
        tiempos,
        curvas_anim[nombre],
        label=nombre,
        color=colores[nombre],
        linewidth=2
    )

lineas_tiempo = {}
for nombre in nombres:
    linea = ax_rt.axvline(
        x=0,
        color=colores[nombre],
        linestyle="--",
        alpha=0.7
    )
    lineas_tiempo[nombre] = linea

ax_rt.set_title(f"Sincronizacion en el tiempo (K = {K_anim})")
ax_rt.set_xlabel("Tiempo (s)")
ax_rt.set_ylabel("r(t)")
ax_rt.set_ylim(0, 1.05)
ax_rt.grid(True)
ax_rt.legend(fontsize=9)

# ==========================================
# Grafica 2: sincronizacion vs K
# ==========================================

for nombre in nombres:
    ax_k.plot(
        valores_K,
        curvas_K[nombre],
        marker="o",
        label=nombre,
        color=colores[nombre],
        linewidth=2,
        markersize=4
    )

# linea vertical para señalar K_anim
linea_K = ax_k.axvline(
    x=K_anim,
    color="black",
    linestyle="--",
    linewidth=2,
    label=f"K anim = {K_anim}"
)

ax_k.set_title("Sincronizacion en funcion de K")
ax_k.set_xlabel("Acoplamiento K (rad/s)")
ax_k.set_ylabel("Sincronizacion promedio final")
ax_k.set_ylim(0, 1.05)
ax_k.grid(True)
ax_k.legend(fontsize=9)

# ==========================================
# Funcion de actualizacion
# ==========================================

def actualizar(frame):

    idx = indices[frame]
    t = tiempos[idx]

    artistas = []

    for nombre in nombres:

        theta = resultados_anim[nombre][idx]
        omega = escenarios[nombre]

        # quitar rotacion media para verla mejor
        theta_vis = theta - np.mean(omega) * t

        x = np.cos(theta_vis)
        y = np.sin(theta_vis)

        puntos[nombre].set_data(x, y)

        z = np.mean(np.exp(1j * theta_vis))
        r = np.abs(z)

        vectores[nombre].set_data(
            [0, np.real(z)],
            [0, np.imag(z)]
        )

        textos_r[nombre].set_text(f"r(t) = {r:.3f}")

        artistas.extend([puntos[nombre], vectores[nombre], textos_r[nombre]])

        # mover la linea vertical de la grafica r(t)
        lineas_tiempo[nombre].set_xdata([t, t])
        artistas.append(lineas_tiempo[nombre])

    fig.suptitle(
        f"Modelo de Kuramoto | t = {t:.2f} s | K = {K_anim}",
        fontsize=16
    )

    artistas.append(linea_K)

    return artistas

# ==========================================
# Crear y guardar animacion
# ==========================================

animacion = FuncAnimation(
    fig,
    actualizar,
    frames=len(indices),
    interval=120,   # más lento
    blit=False
)

animacion.save(
    "animacion_estados_con_graficas.gif",
    writer=PillowWriter(fps=8)
)

plt.close(fig)

print("Animacion guardada: animacion_estados_con_graficas.gif")
