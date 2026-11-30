# Frequency modeling in different cognitive states

### Paola Castillo Camacho

### Affiliations

- Autonomous University of Mexico (UNAM)

- National School of Higher Studies (ENES)

# Brain Wave Synchronization Using the Kuramoto Order Parameter

## Description

This project explores phase synchronization in brain activity using the Kuramoto model and real electroencephalography (EEG) data recorded during meditation.

The project consists of two parts:

1. **Mathematical simulation:** Implementation of the Kuramoto model using the fourth-order Runge-Kutta method (RK4) to illustrate collective synchronization.
2. **Experimental EEG analysis:** Application of the Kuramoto order parameter to real EEG recordings from the L-FAME dataset to investigate Alpha-band phase synchronization during meditation.

The main objective is to analyze how collective phase synchronization evolves over time during a meditation session.

## Kuramoto Model

The Kuramoto model describes the collective behavior of interacting oscillators, each with its own natural frequency.

**Governing equation**

$$
\frac{d\theta_i}{dt}=\omega_i+\frac{K}{N}\sum_{j=1}^{N}\sin(\theta_j-\theta_i)
$$

Where:

- $\theta_i(t)$: Phase of oscillator $i$.
- $\omega_i$: Natural angular frequency of oscillator $i$.
- $K$: Coupling strength between oscillators.
- $N$: Number of oscillators.

The model can be numerically integrated using the fourth-order Runge-Kutta method (RK4).

### Kuramoto Order Parameter

Collective synchronization is quantified using:

$$
r(t)e^{i\psi(t)}=\frac{1}{N}\sum_{j=1}^{N}e^{i\theta_j(t)}
$$

Where:

- $r(t)\in[0,1]$: Degree of collective phase alignment.
- $\psi(t)$: Mean phase of the oscillator population.

Values near 0 indicate highly dispersed phases, while values near 1 indicate strong phase alignment.

Unlike the differential equations, the order parameter can also be calculated directly from experimentally measured phases.

## Mathematical Simulation

An initial simulation was implemented using RK4 to illustrate the synchronization mechanism of the Kuramoto model.

<img src="resultados/animaciones/kuramoto.gif" alt="Kuramoto simulation" width="600">

| Measurement | Order Parameter |
|---|---:|
| Initial synchronization | 0.560 |
| Final synchronization | 0.954 |

The simulation shows how interactions between oscillators can produce collective synchronization.

The order parameter increased from 0.560 to 0.954, approaching complete phase alignment.

This simulation provides a mathematical introduction to synchronization. Its parameters and results are independent of the experimental EEG analysis.

---

## Brain Waves and EEG

Electroencephalography (EEG) records electrical potential differences at the scalp, reflecting the combined activity of neuronal populations.

EEG signals are commonly analyzed through frequency bands:

| Band | Approximate Frequency |
|---|---|
| Delta | 0.5–4 Hz |
| Theta | 4–8 Hz |
| Alpha | 8–13 Hz |
| Beta | 13–30 Hz |
| Gamma | 30–80 Hz |

The experimental analysis focuses on the **Alpha band (8–13 Hz)**, which has been associated with relaxed wakefulness and changes in neural oscillatory activity during some meditation practices.

<img src="resultados/graficas/bandas_eeg_sinteticas.png" alt="Illustration of EEG frequency bands" width="500">

*Illustrative synthetic EEG signals. These are not recordings from L-FAME.*

## Experimental Dataset: L-FAME

The experimental analysis uses the **L-FAME (Longitudinal Focused Attention Meditation)** dataset, which provides EEG recordings collected during meditation.

Dataset: https://huggingface.co/datasets/L-FAME-Dataset-Benchmark/L-FAME

The selected recording corresponds to participant `sub-005`, during a silent meditation session.

| Property | Value |
|---|---|
| EEG channels | 64 |
| Sampling frequency | 250 Hz |
| Recording duration | 480 seconds |
| Total samples per channel | 120,000 |
| Analyzed frequency band | Alpha (8–13 Hz) |

### Methodology

The EEG analysis follows these steps:

1. Load the preprocessed EEG recording.
2. Apply a band-pass filter to isolate Alpha activity.
3. Extract the instantaneous phase of each channel using the Hilbert transform.
4. Calculate the Kuramoto order parameter at each time point.
5. Analyze the temporal evolution of collective phase alignment.
6. Calculate mean synchronization in 10-second windows.

For this analysis, each EEG channel is treated as a phase signal.

The Kuramoto order parameter is calculated as:

$$
r(t)=\left|\frac{1}{64}\sum_{j=1}^{64}e^{i\theta_j(t)}\right|
$$

Here, $\theta_j(t)$ represents the instantaneous Alpha-band phase of EEG channel $j$.

This procedure uses phases derived from real EEG recordings rather than simulated oscillator frequencies.

## EEG Synchronization Results

The following values were obtained from the selected meditation recording:

| Measurement | Result |
|---|---:|
| Mean synchronization | 0.6204 |
| Minimum synchronization | 0.0010 |
| Maximum synchronization | 0.9935 |

The mean Kuramoto order parameter was **0.6204**, indicating appreciable collective phase alignment among the EEG channels during the meditation recording.

The instantaneous synchronization varied throughout the session, reaching values close to both 0 and 1.

These results indicate that Alpha-band phase alignment is not constant during the recording.

However, the minimum and maximum are instantaneous measurements and should not be interpreted as sustained states of complete synchronization or desynchronization.

### Temporal Window Analysis

To examine synchronization over longer intervals, the order parameter was averaged using **10-second windows**.

For a window containing $M$ samples, mean synchronization is calculated as:

$$
\overline r_w=\frac{1}{M}\sum_{k=1}^{M}r(t_k)
$$

This approach reduces the influence of rapid instantaneous fluctuations and makes it easier to identify periods of relatively higher or lower phase alignment.

The resulting graph shows the temporal evolution of mean synchronization throughout the meditation session.

![Alpha-band synchronization using 10-second windows](resultados_eeg/sincronizacion_alfa_ventanas_10s.png)

The corresponding numerical results are saved in:

`resultados_eeg/sincronizacion_alfa_ventanas_10s.csv`

### Synchronization Visualization

The EEG phases are also represented as points moving around a unit circle.

Each point corresponds to the instantaneous Alpha-band phase of one EEG channel.

The animation shows the phase distribution alongside the evolution of the Kuramoto order parameter.

![EEG synchronization animation](resultados_eeg/animacion_eeg_alfa.gif)

When the phases become more aligned, the order parameter increases. When the phases become more dispersed, it decreases.

## Interpretation and Limitations

The experimental results show time-varying collective Alpha-band phase alignment during the selected meditation session.

However, several limitations must be considered:

- The analysis uses one participant and one meditation recording.
- Without a comparison condition, the results cannot establish that meditation increases synchronization.
- Synchronization between scalp EEG channels does not necessarily imply direct connectivity between specific brain regions.
- Volume conduction, common references, filtering, and other signal-processing effects can influence phase synchronization measurements.
- The experimental analysis applies the **Kuramoto order parameter**, but does not estimate the coupling strength $K$ or solve the Kuramoto differential equations from EEG data.

Therefore, this project describes the synchronization patterns observed in a real EEG recording without claiming a causal effect of meditation on brain synchronization.

## Conclusion

The Kuramoto model provides a mathematical framework for understanding collective phase synchronization.

The initial RK4 simulation illustrates how interacting oscillators can develop coordinated behavior.

The experimental analysis extends this framework by applying the Kuramoto order parameter to real EEG recordings from the L-FAME dataset.

The selected meditation recording exhibited a mean Alpha-band order parameter of **0.6204**, with substantial temporal variation.

Together, the simulation and experimental analysis illustrate the distinction between mathematically generated synchronization and phase alignment measured from real brain signals.

---

## References

### Kuramoto Model

Acebrón, J. A., Bonilla, L. L., Pérez Vicente, C. J., Ritort, F., & Spigler, R. (2005). The Kuramoto model: A simple paradigm for synchronization phenomena. *Reviews of Modern Physics, 77*, 137–185.

https://doi.org/10.1103/RevModPhys.77.137

### EEG and Phase Synchronization

Newson, J. J., & Thiagarajan, T. C. (2019). EEG Frequency Bands in Psychiatric Disorders: A Review of Resting State Studies. *Frontiers in Human Neuroscience, 12*, 521.

https://doi.org/10.3389/fnhum.2018.00521

Lachaux, J. P., Rodriguez, E., Martinerie, J., & Varela, F. J. (1999). Measuring phase synchrony in brain signals. *Human Brain Mapping, 8*(4), 194–208.

https://pubmed.ncbi.nlm.nih.gov/10619414/

### Experimental Dataset

L-FAME: Longitudinal Focused Attention Meditation Dataset and Benchmark.

https://huggingface.co/datasets/L-FAME-Dataset-Benchmark/L-FAME

### Numerical Methods

Hairer, E., Nørsett, S. P., & Wanner, G. (1993). *Solving Ordinary Differential Equations I: Nonstiff Problems*. Springer.
  https://doi.org/10.1007/978-3-540-78862-1
