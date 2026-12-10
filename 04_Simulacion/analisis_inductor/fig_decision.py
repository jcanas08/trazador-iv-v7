#!/usr/bin/env python3
"""Figura de decisión: L vs t de barrido y densidad de muestras por decil."""
import numpy as np
from scipy.optimize import brentq, fsolve
from scipy.integrate import solve_ivp
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def make_panel(Voc, Isc, nVt, Rs, Rsh):
    def eqs(x):
        Iph, Io = x
        return [Iph - Io*(np.exp(Isc*Rs/nVt)-1) - Isc*Rs/Rsh - Isc,
                Iph - Io*(np.exp(Voc/nVt)-1) - Voc/Rsh]
    Iph, Io = fsolve(eqs, [Isc*1.001, Isc*np.exp(-Voc/nVt)])
    def I_of_V(V):
        return brentq(lambda I: Iph-Io*(np.exp((V+I*Rs)/nVt)-1)-(V+I*Rs)/Rsh-I, -1e-6, Isc*1.5)
    def V_of_I(I):
        return brentq(lambda V: Iph-Io*(np.exp((V+I*Rs)/nVt)-1)-(V+I*Rs)/Rsh-I, -1.0, Voc*1.25)
    return I_of_V, V_of_I

P = {
 'V6 (22.7 V / 8.8 A)': dict(Voc=22.68, Isc=8.82,  nVt=1.20, Rs=0.15, Rsh=600.0),
 'V7 (72 V / 26 A)':    dict(Voc=72.00, Isc=26.00, nVt=2.20, Rs=0.25, Rsh=200.0),
}
M = {k: make_panel(**v) for k, v in P.items()}

# --- L necesario vs tiempo (carga inductiva) ---
def J_ind(p, I_of_V, V_of_I):
    I = np.linspace(1e-6, 0.995*p['Isc'], 8000)
    V = np.array([max(V_of_I(i), 1e-6) for i in I])
    return np.trapezoid(1/V, I)
def J_cap(p, I_of_V):
    V = np.linspace(0, 0.95*p['Voc'], 8000)
    I = np.array([max(I_of_V(v), 1e-9) for v in V])
    return np.trapezoid(1/I, V)

fig, ax = plt.subplots(1, 2, figsize=(11.2, 4.0))
ts = np.linspace(5e-3, 80e-3, 200)
for (name, p), c in zip(P.items(), ['tab:blue', 'tab:red']):
    Ji = J_ind(p, *M[name]); Jc = J_cap(p, M[name][0])
    ax[0].plot(ts*1e3, Ji*ts*1e3, color=c, lw=2, label=f'{name}: L = {0.030/Ji*1e3:.0f} mH a 30 ms')
    ax[0].plot(30, 0.030/Ji*1e3, 'o', color=c, ms=5)
    ax[0].annotate(f'{0.030/Ji*1e3:.0f} mH', (30, 0.030/Ji*1e3), textcoords='offset points',
                   xytext=(7, 4), fontsize=8, color=c)
ax[0].axvspan(20, 45, color='0.85', zorder=0)
ax[0].set_yscale('log')
ax[0].set_xlabel('tiempo de barrido (ms)'); ax[0].set_ylabel('L necesaria (mH)')
ax[0].set_title('Carga inductiva: L para barrer en 20–45 ms')
ax[0].grid(alpha=.3, which='both'); ax[0].legend(fontsize=7, loc='upper left')
ax[0].text(0.03, 0.05, 'Equivalente capacitivo a 30 ms:\n11,4 mF (V6) · 10,7 mF (V7)',
           transform=ax[0].transAxes, fontsize=7.5, va='bottom',
           bbox=dict(fc='white', ec='0.7', alpha=.9))

# --- densidad de muestras por decil de V, 30 ms, 10 kSPS ---
p = P['V7 (72 V / 26 A)']; I_of_V, V_of_I = M['V7 (72 V / 26 A)']
C = 0.030/J_cap(p, I_of_V)
L = 0.030/J_ind(p, *M['V7 (72 V / 26 A)'])
# cap: V(t) hasta 0.95 Voc
def cap_rhs(t, y): return [I_of_V(min(max(y[0], 0), 0.999*p['Voc']))/C]
def e_cap(t, y): return y[0] - 0.95*p['Voc']
e_cap.terminal = True; e_cap.direction = 1
solc = solve_ivp(cap_rhs, [0, 0.2], [0.0], method='LSODA', rtol=1e-8, atol=1e-10,
                 dense_output=True, max_step=2e-4, events=e_cap)
tc = solc.t_events[0][0]
# ind: I(t) hasta V=0.05 Voc
def ind_rhs(t, y):
    I = min(max(y[0], 0), 0.999999*p['Isc'])
    return [(V_of_I(I) - 0.05*I)/L]
def e_ind(t, y):
    return V_of_I(min(max(y[0], 0), 0.999999*p['Isc'])) - 0.05*p['Voc']
e_ind.terminal = True; e_ind.direction = -1
soli = solve_ivp(ind_rhs, [0, 0.5], [0.0], method='LSODA', rtol=1e-8, atol=1e-10,
                 dense_output=True, max_step=2e-4, events=e_ind)
ti = soli.t_events[0][0]
print('t_cap=%.1f ms  t_ind=%.1f ms' % (tc*1e3, ti*1e3))

for fs, lbl, col in [(10000, '10 kSPS', 'tab:purple')]:
    t = np.arange(0, tc, 1/fs)
    Vc = np.clip(solc.sol(t)[0], 0, p['Voc'])
    ti_vec = np.arange(0, ti, 1/fs)
    Vi = np.array([V_of_I(min(max(i, 0), 0.999999*p['Isc'])) for i in soli.sol(ti_vec)[0]])
    bc = np.bincount(np.clip((Vc/p['Voc']*10).astype(int), 0, 9), minlength=10)
    bi = np.bincount(np.clip((Vi/p['Voc']*10).astype(int), 0, 9), minlength=10)
    x = np.arange(10)
    ax[1].bar(x-0.2, bc, 0.4, color='tab:blue', label='banco capacitivo')
    ax[1].bar(x+0.2, bi, 0.4, color='tab:red', label='carga inductiva')
ax[1].set_xticks(range(10), [f'{i*10}-{(i+1)*10}' for i in range(10)], fontsize=7)
ax[1].set_xlabel('V / Voc (%)'); ax[1].set_ylabel('muestras por decil (300 totales)')
ax[1].set_title('Reparto de 300 muestras en 30 ms (V7)')
ax[1].text(0.03, 0.93, 'inductiva: 97% en V>0,8 Voc\ncapacitiva: ~uniforme',
           transform=ax[1].transAxes, fontsize=7.5, va='top',
           bbox=dict(fc='white', ec='0.7', alpha=.9))
ax[1].grid(axis='y', alpha=.3); ax[1].legend(fontsize=8)
plt.tight_layout(); plt.savefig('fig_decision_inductor.png', dpi=170)
print('C_30ms=%.2f mF  L_30ms=%.1f mH' % (C*1e3, L*1e3))
print('cap deciles', bc, bc.sum())
print('ind deciles', bi, bi.sum())
