"""Sincronizacion de fases EEG real durante meditacion (L-FAME).

Lee un .npy preprocesado con forma (canales, muestras), filtra Alfa,
extrae fases por Hilbert y calcula el parametro de orden de Kuramoto.
NO simula la ecuacion diferencial ni inventa valores de K.
"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from scipy.signal import butter, sosfiltfilt, hilbert

# ========== CONFIGURACION ==========
# Cambia esta ruta por el nombre o la ruta real de TU archivo .npy.
ARCHIVO_EEG = Path('sub-005_ses-posmedita_task-Medita_eeg_preproc.npy')
FS = 250.0                   # Hz: frecuencia de muestreo documentada en L-FAME
BANDA_ALFA = (8.0, 13.0)     # Hz: eleccion de banda para el analisis
MARGEN_SEG = 2.0             # excluir extremos tras el filtrado
FOTOGRAMAS = 180             # solo afecta al GIF, no al calculo de r(t)
FPS_GIF = 9
VENTANA_SEG = 10.0           # Promedios no superpuestos de 10 segundos
SALIDA = Path('resultados_eeg')


def main():
    if not ARCHIVO_EEG.is_file():
        raise FileNotFoundError(
            f'No se encontro {ARCHIVO_EEG}. Coloca tu .npy junto a este script '
            'o modifica ARCHIVO_EEG con su ruta real.'
        )
    SALIDA.mkdir(parents=True, exist_ok=True)
    eeg = np.load(ARCHIVO_EEG, allow_pickle=False)
    if eeg.ndim != 2:
        raise ValueError(f'Se esperaba matriz (canales, muestras), se obtuvo {eeg.shape}')
    n_canales, n_muestras = eeg.shape
    if n_canales < 2 or n_muestras < FS * (2 * MARGEN_SEG + 5):
        raise ValueError(f'Datos insuficientes: {eeg.shape}')
    if not np.isfinite(eeg).all():
        raise ValueError('El archivo tiene NaN o infinito. Revisar datos antes de filtrar.')
    print(f'EEG cargado: {eeg.shape}; duracion = {n_muestras/FS:.1f} s; FS={FS:g} Hz')

    # Filtrado de fase cero: banda Alfa; axis=1 corresponde al tiempo.
    sos = butter(4, BANDA_ALFA, btype='bandpass', fs=FS, output='sos')
    eeg_alfa = sosfiltfilt(sos, eeg.astype(np.float64), axis=1)
    fases = np.angle(hilbert(eeg_alfa, axis=1))

    # Eliminar margen por posibles efectos de borde del filtro / Hilbert.
    margen = int(MARGEN_SEG * FS)
    fases = fases[:, margen:-margen]
    tiempos = (np.arange(fases.shape[1]) + margen) / FS

    # Orden de Kuramoto: magnitud de la media de fasores en cada instante.
    z = np.mean(np.exp(1j * fases), axis=0)
    r = np.abs(z)
    print(f'r promedio = {r.mean():.4f}')
    print(f'r minimo = {r.min():.4f}; r maximo = {r.max():.4f}')

    # Promediar r(t) en ventanas de 10 segundos sin superposicion.
    # La comparacion se hace sobre la parte util, tras excluir margenes.
    fin = tiempos[-1] + 1 / FS
    bordes = np.arange(tiempos[0], fin + VENTANA_SEG, VENTANA_SEG)
    ventanas = []
    for inicio, limite in zip(bordes[:-1], bordes[1:]):
        if inicio >= fin:
            break
        cierre = min(limite, fin)
        seleccion = (tiempos >= inicio) & (tiempos < cierre)
        if not seleccion.any():
            continue
        tramo = r[seleccion]
        ventanas.append((inicio, cierre, (inicio + cierre) / 2,
                         float(tramo.mean()), float(tramo.std()), len(tramo)))

    np.savetxt(
        SALIDA / 'sincronizacion_alfa_ventanas_10s.csv',
        np.array(ventanas), delimiter=',',
        header='inicio_s,fin_s,centro_s,r_promedio,r_desviacion,n_muestras',
        comments='', fmt=['%.3f','%.3f','%.3f','%.6f','%.6f','%d']
    )
    centros = np.array([fila[2] for fila in ventanas])
    promedios = np.array([fila[3] for fila in ventanas])
    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.plot(centros, promedios, 'o-', color='teal', ms=3, lw=1.5,
            label='Promedio por ventana (10 s)')
    ax.axhline(r.mean(), color='darkorange', ls='--',
               label=f'Promedio global: {r.mean():.4f}')
    ax.set(xlabel='Tiempo del registro (s)', ylabel='Promedio de r(t)',
           title='Sincronizacion Alfa por ventanas de 10 segundos')
    ax.set_ylim(0, 1.02)
    ax.grid(alpha=.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(SALIDA / 'sincronizacion_alfa_ventanas_10s.png', dpi=180)
    plt.close(fig)
    print(f'Ventanas analizadas: {len(ventanas)}; '
          f'promedio minimo por ventana = {promedios.min():.4f}; '
          f'promedio maximo por ventana = {promedios.max():.4f}')

    # 1. Grafica temporal de r(t).
    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.plot(tiempos, r, color='teal', lw=1)
    ax.axhline(r.mean(), color='darkorange', linestyle='--',
               label=f'Promedio: {r.mean():.3f}')
    ax.set(xlabel='Tiempo de registro (s)', ylabel='Parametro r(t)',
           title='Sincronizacion de fases EEG durante meditacion — Alfa (8–13 Hz)')
    ax.set_ylim(0, 1.02)
    ax.grid(alpha=.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(SALIDA / 'sincronizacion_alfa.png', dpi=180)
    plt.close(fig)

    # 2. GIF: circulo de fases + curva de r(t) con punto movil.
    indices = np.unique(np.linspace(0, len(tiempos)-1, FOTOGRAMAS, dtype=int))
    # Quitamos solo la fase MEDIA del instante para visualizar dispersion.
    # Esto no altera r(t) y evita vueltas rapidas en el GIF.
    fases_muestra = fases[:, indices] - np.angle(z[indices])[None, :]
    xs, ys = np.cos(fases_muestra), np.sin(fases_muestra)

    fig, (ax_circulo, ax_r) = plt.subplots(1, 2, figsize=(12, 5),
                                           gridspec_kw={'width_ratios':[1, 1.6]})
    ax_circulo.add_patch(plt.Circle((0, 0), 1, fill=False, color='#999999'))
    ax_circulo.set(xlim=(-1.15, 1.15), ylim=(-1.15, 1.15),
                   title=f'{n_canales} canales EEG — fases relativas')
    ax_circulo.set_aspect('equal')
    ax_circulo.axis('off')
    puntos, = ax_circulo.plot([], [], 'o', ms=4, color='teal', alpha=.85)
    vector, = ax_circulo.plot([], [], '-', lw=3, color='darkorange')
    texto = ax_circulo.text(0, -1.12, '', ha='center')

    ax_r.plot(tiempos, r, color='teal', lw=1)
    ax_r.set(xlim=(tiempos[0], tiempos[-1]), ylim=(0, 1.02),
             xlabel='Tiempo de registro (s)', ylabel='r(t)',
             title='Sincronizacion medida con EEG real')
    ax_r.grid(alpha=.25)
    marcador, = ax_r.plot([], [], 'o', color='darkorange', ms=9)
    linea = ax_r.axvline(tiempos[0], color='darkorange', alpha=.5, ls='--')

    def actualizar(frame):
        i = indices[frame]
        puntos.set_data(xs[:, frame], ys[:, frame])
        # Tras quitar la fase media, el vector apunta al eje x y mide r(t).
        vector.set_data([0, r[i]], [0, 0])
        texto.set_text(f't = {tiempos[i]:.1f} s   |   r = {r[i]:.3f}')
        marcador.set_data([tiempos[i]], [r[i]])
        linea.set_xdata([tiempos[i], tiempos[i]])
        return puntos, vector, texto, marcador, linea

    anim = FuncAnimation(fig, actualizar, frames=len(indices), interval=1000/FPS_GIF,
                         blit=False)
    fig.tight_layout()
    anim.save(SALIDA / 'animacion_eeg_alfa.gif', writer=PillowWriter(fps=FPS_GIF))
    plt.close(fig)
    print(f'Archivos generados en: {SALIDA.resolve()}')


if __name__ == '__main__':
    main()
