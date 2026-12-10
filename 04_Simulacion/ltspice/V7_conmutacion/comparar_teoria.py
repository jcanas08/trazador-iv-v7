import numpy as np
from pathlib import Path

# --- parámetros del panel y del circuito ---
N = 1.3
Vt = 0.02585
Rs = 0.2          # resistencia serie del panel (modelo)
Rp = 10e3         # resistencia paralelo
Rext = 0.0138     # 2 x 5.9 mOhm Q1 + 2 mOhm shunt
C = 6.6e-3        # 3 x 2200 uF
RD = 10.0 + 0.044 # RD + Rds_on Q2
tau = RD * C

def panel_current(Vc, Isc, Voc):
    """Corriente del panel de un diodo, estable en log-espacio."""
    # resolver I = Isc - Isc*exp(-(Voc - Vint)/(N*Vt)) - Vint/Rp
    # con Vint = Vc + I*(Rs+Rext)
    I = Isc
    for _ in range(80):
        Vint = Vc + I*(Rs+Rext)
        d = (Voc - Vint)/(N*Vt)
        diode = Isc*np.exp(-d) if d > -700 else 0.0
        Inew = Isc - diode - Vint/Rp
        if abs(Inew-I) < 1e-12:
            I = Inew; break
        I = Inew
    return max(I, 1e-9)

def charge_curve(Isc, Voc, tmax=0.7, n=4000):
    V = np.linspace(0, Voc*0.9995, n)
    I = np.array([panel_current(v, Isc, Voc) for v in V])
    # t(V) = C * integral_0^V dV/I
    dt = np.diff(V)/np.maximum((I[:-1]+I[1:])/2, 1e-9)
    t = np.concatenate([[0], np.cumsum(dt)])*C
    return t, V

def v_at(t_target, Isc, Voc):
    t, V = charge_curve(Isc, Voc)
    if t_target <= t[-1]:
        return float(np.interp(t_target, t, V))
    return float(V[-1])

def t_at_v(v_target, Isc, Voc):
    t, V = charge_curve(Isc, Voc)
    return float(np.interp(v_target, V, t))

# --- simulación: Vbanco a 140 ms y descarga ---
base = Path("/home/jc/Projects/Trazador/04_Simulacion/ltspice/V7_conmutacion/csv")
labels = {0:(5,60),1:(5,100),2:(10,60),3:(10,100),4:(15,60),5:(15,100)}

print("CARGA: Vbanco a 140 ms")
print(f"{'panel':>12} {'simple':>9} {'exacta':>9} {'sim':>9} {'sim-exacta':>11}")
for i,(Isc,Voc) in labels.items():
    d = np.loadtxt(base/f"caso_{i}.csv", delimiter=",", skiprows=1)
    t = d[:,0]; vbank = d[:,1]
    sim = float(np.interp(0.140, t, vbank))
    simple = Isc*0.140/C
    exact = v_at(0.140, Isc, Voc)
    print(f"{Isc:2d}A/{Voc:3d}V {simple:9.2f} {exact:9.2f} {sim:9.2f} {sim-exact:11.2f}")

print("\nCARGA: tiempo a 95% de Voc")
print(f"{'panel':>12} {'simple_ms':>10} {'exacta_ms':>10} {'sim_ms':>9}")
for i,(Isc,Voc) in labels.items():
    d = np.loadtxt(base/f"caso_{i}.csv", delimiter=",", skiprows=1)
    t = d[:,0]; vbank = d[:,1]
    # tiempo en que la simulación alcanza 0.95*Voc (si lo alcanza en 150 ms)
    idx = np.where(vbank >= 0.95*Voc)[0]
    sim_t = t[idx[0]]*1e3 if len(idx) else float('nan')
    simple_t = C*0.95*Voc/Isc*1e3
    exact_t = t_at_v(0.95*Voc, Isc, Voc)*1e3
    print(f"{Isc:2d}A/{Voc:3d}V {simple_t:10.1f} {exact_t:10.1f} {sim_t:9.1f}")

print(f"\nDESCARGA: tau = {tau*1e3:.2f} ms; 5*tau = {5*tau*1e3:.1f} ms")
print(f"{'panel':>12} {'V0@160':>9} {'V@560 sim':>10} {'V@560 teor':>11} {'error_%':>8} {'t5V sim':>8} {'t5V teor':>9}")
for i,(Isc,Voc) in labels.items():
    d = np.loadtxt(base/f"caso_{i}.csv", delimiter=",", skiprows=1)
    t = d[:,0]; vbank = d[:,1]
    v0 = float(np.interp(0.160, t, vbank))
    v560 = float(np.interp(0.560, t, vbank))
    vteor = v0*np.exp(-(0.560-0.160)/tau)
    err = (v560-vteor)/vteor*100 if vteor > 1e-6 else float('nan')
    # tiempo a 5 V después de 160 ms
    idx = np.where((t >= 0.160) & (vbank <= 5.0))[0]
    t5 = (t[idx[0]]-0.160)*1e3 if len(idx) else float('nan')
    t5teor = tau*np.log(v0/5.0)*1e3 if v0 > 5 else float('nan')
    print(f"{Isc:2d}A/{Voc:3d}V {v0:9.2f} {v560:10.3f} {vteor:11.3f} {err:8.1f} {t5:8.1f} {t5teor:9.1f}")
