#!/usr/bin/env python3
"""Comparación cuantitativa: banco capacitivo vs carga inductiva vs L en serie.
Modelo de un diodo; panel V6 (150 W) y envolvente V7 (100 V/30 A).
"""
import numpy as np
from scipy.optimize import brentq, fsolve
from scipy.integrate import solve_ivp
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def make_panel(Voc, Isc, nVt, Rs, Rsh):
    def eqs(x):
        Iph, Io = x
        e1 = Iph - Io*(np.exp(Isc*Rs/nVt)-1) - Isc*Rs/Rsh - Isc
        e2 = Iph - Io*(np.exp(Voc/nVt)-1) - Voc/Rsh
        return [e1, e2]
    Iph, Io = fsolve(eqs, [Isc*1.001, Isc*np.exp(-Voc/nVt)], full_output=False)
    def I_of_V(V):
        f = lambda I: Iph - Io*(np.exp((V+I*Rs)/nVt)-1) - (V+I*Rs)/Rsh - I
        return brentq(f, -1e-6, Isc*1.5)
    def V_of_I(I):
        f = lambda V: Iph - Io*(np.exp((V+I*Rs)/nVt)-1) - (V+I*Rs)/Rsh - I
        return brentq(f, -1.0, Voc*1.25)
    return I_of_V, V_of_I

def max_power(I_of_V, Voc, Isc):
    V = np.linspace(0, Voc, 4000)
    I = np.array([I_of_V(v) for v in V])
    P = V*I
    k = np.argmax(P)
    return V[k], I[k], P[k]

panels = {
    'V6 (150 W)':      dict(Voc=22.68, Isc=8.82,  nVt=1.20, Rs=0.15, Rsh=600.0),
    'V7 (100 V/30 A)': dict(Voc=72.0,  Isc=26.0,  nVt=2.20, Rs=0.25, Rsh=200.0),
}

print('='*78)
print('MPP del modelo y comprobación de forma de curva')
print('='*78)
models = {}
for name, p in panels.items():
    m = make_panel(**p)
    models[name] = m
    Vmp, Imp, Pmp = max_power(m[0], p['Voc'], p['Isc'])
    print(f"{name:18s} Voc={p['Voc']:5.1f} Isc={p['Isc']:5.2f}  Vmp={Vmp:5.2f} Imp={Imp:5.2f} Pmp={Pmp:6.1f} W  FF={Pmp/(p['Voc']*p['Isc']):.3f}")

print()
print('='*78)
print('1) BARRIDO CAPACITIVO: C necesario para 20/30/45 ms  (integral exacta)')
print('='*78)
t_targets = [0.020, 0.030, 0.045]
for name, p in panels.items():
    I_of_V, _ = models[name]
    for Vfrac in (0.95,):
        V = np.linspace(0, Vfrac*p['Voc'], 20000)
        I = np.array([max(I_of_V(v), 1e-9) for v in V])
        J = np.trapezoid(1.0/I, V)      # s/F
        row = []
        for t in t_targets:
            C = t/J
            row.append(f"{t*1e3:2.0f} ms -> C={C*1e3:6.2f} mF (E=0.5 C Voc^2={0.5*C*(Vfrac*p['Voc'])**2:5.1f} J)")
        print(f"{name:18s} J={J:.3e} s/F | " + ' | '.join(row))

print()
print('='*78)
print('2) CARGA INDUCTIVA: L necesario para 20/30/45 ms  (integral exacta)')
print('='*78)
for name, p in panels.items():
    _, V_of_I = models[name]
    Iend = p['Isc']*0.995
    I = np.linspace(1e-6, Iend, 20000)
    V = np.array([max(V_of_I(i), 1e-6) for i in I])
    J = np.trapezoid(1.0/V, I)          # s/H
    row = []
    for t in t_targets:
        L = t/J
        row.append(f"{t*1e3:2.0f} ms -> L={L*1e3:7.1f} mH (E=0.5 L Isc^2={0.5*L*Iend**2:5.1f} J)")
    print(f"{name:18s} J={J:.3e} s/H | " + ' | '.join(row))
    # tiempo con L = 0.98 mH (el del paper)
    Lp = 0.98e-3
    print(f"{'':18s} con L=0.98 mH (Borekci) -> t = {Lp*J*1e6:.0f} us")

print()
print('='*78)
print('3) L EN SERIE CON EL BANCO: transitorio (V7, C=6.6 mF, ESR=50 mOhm, R=50 mOhm)')
print('='*78)
p = panels['V7 (100 V/30 A)']
I_of_V, V_of_I = models['V7 (100 V/30 A)']
C = 6.6e-3
Voc, Isc = p['Voc'], p['Isc']

def sim(L, tmax=0.08, npts=20000):
    Rser = 0.05 + 0.05
    def rhs(t, y):
        IL, Vc = y
        Vp = V_of_I(np.clip(IL, 0, Isc*0.999999))
        dIL = (Vp - Vc - Rser*IL)/L if L > 0 else 0.0
        dVc = IL/C
        return [dIL, dVc]
    if L <= 0:
        # L=0: ecuación algebraica, integramos sólo Vc con I=I_of_V(Vc+R*I) aprox I_of_V(Vc)
        def rhs0(t, y):
            Vc = y[0]
            return [I_of_V(min(Vc, Voc*0.999))/C]
        def hit(t, y): return y[0] - 0.985*Voc
        hit.terminal = True; hit.direction = 1
        sol = solve_ivp(rhs0, [0, tmax], [0.0], method='LSODA', rtol=1e-9, atol=1e-12,
                        dense_output=True, max_step=1e-5, events=hit)
        t_end = sol.t_events[0][0] if len(sol.t_events[0]) else tmax
        tt = np.linspace(0, t_end, npts)
        Vc = sol.sol(tt)[0]
        IL = np.array([I_of_V(min(v, 0.985*Voc)) for v in Vc])
        return tt, IL, Vc
    sol = solve_ivp(rhs, [0, tmax], [0.0, 0.0], method='LSODA', rtol=1e-7, atol=1e-9,
                    dense_output=True, max_step=5e-4)
    tt = np.linspace(0, tmax, npts)
    IL, Vc = sol.sol(tt)
    return tt, IL, Vc

fig, axes = plt.subplots(1, 2, figsize=(11, 3.9))
for L, lbl, col in [(0, 'sin L (base)', 'k'), (10e-6, 'L=10 uH', 'tab:blue'),
                    (100e-6, 'L=100 uH', 'tab:orange'), (1e-3, 'L=1 mH', 'tab:red')]:
    tt, IL, Vc = sim(L)
    # tiempo en que V_c llega a 0.95 Voc
    idx = np.where(Vc >= 0.95*Voc)[0]
    t95 = tt[idx[0]] if len(idx) else np.nan
    print(f"L={L*1e6:8.1f} uH  t(0.95Voc)={t95*1e3:6.2f} ms  Vc_max={Vc.max():6.2f} V "
          f"(+{100*(Vc.max()/Voc-1):4.1f}%)  no-monotónica: {np.sum(np.diff(Vc)<-1e-3)} muestras")
    axes[0].plot(tt*1e3, Vc, color=col, lw=1.3, label=lbl)
    axes[1].plot(Vc, IL, color=col, lw=1.3, label=lbl)
axes[0].set_xlim(0, 60); axes[0].set_xlabel('t (ms)'); axes[0].set_ylabel('V_capacitor (V)')
axes[0].set_title('Tensión del banco: efecto de una L en serie'); axes[0].grid(alpha=.3)
axes[0].legend(fontsize=8)
axes[1].set_xlabel('V_panel (V)'); axes[1].set_ylabel('I (A)')
axes[1].set_title('Lugar geométrico V-I (panel, 4 hilos)'); axes[1].grid(alpha=.3)
plt.tight_layout(); plt.savefig('comparacion_L.png', dpi=160)
print('\nfigura: comparacion_L.png')

print()
print('='*78)
print('4) MUESTREO a 5 kSPS (200 us): distribución de puntos por decil de V')
print('='*78)
for L in (0, 1e-3):
    tt, IL, Vc = sim(L, tmax=0.08)
    t95 = tt[np.where(Vc >= 0.95*Voc)[0][0]]
    ts = np.arange(0, float(t95), 200e-6)
    Vs = np.interp(ts, tt, Vc); Is = np.interp(ts, tt, IL)
    dec = np.clip((Vs/Voc*10).astype(int), 0, 9)
    print(f"L={L*1e6:6.1f} uH  muestras hasta 0.95Voc: {len(ts):4d}  por decil: {np.bincount(dec, minlength=10)}")

print()
print('='*78)
print('5) ETAPA DC-DC (V8 en línea): inductor de un buck 72 V -> 48 V, 26 A, 100 kHz')
print('='*78)
for ripple in (0.2, 0.3):
    for fsw in (100e3, 200e3):
        D = 48/72
        Lb = 48*(1-D)/(ripple*26*fsw)
        print(f"ripple {ripple*100:2.0f}%  fsw={fsw/1e3:3.0f} kHz -> L={Lb*1e6:5.1f} uH, "
              f"I_sat>=26 A, E=0.5 L I^2={0.5*Lb*26**2*1e3:4.1f} mJ, P_DCR(5 mOhm)={26**2*0.005:4.1f} W")
