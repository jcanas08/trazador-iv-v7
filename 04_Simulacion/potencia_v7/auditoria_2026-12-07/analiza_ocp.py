#!/usr/bin/env python3
"""Energia e corriente en Q1 durante una falla franca con OCP a 8 y 15 us."""
import numpy as np

def carga(path):
    t, vsw, vb, ip = [], [], [], []
    for line in open(path, errors='ignore'):
        parts = line.split()
        if len(parts) >= 5 and parts[0].isdigit():
            t.append(float(parts[1])); vsw.append(float(parts[2]))
            vb.append(float(parts[3])); ip.append(float(parts[4]))
    return map(np.array, (t, vsw, vb, ip))

for label, path in (("OCP 8 us (TLV3201)", "ocp_p.log"), ("OCP 15 us (TLV3012)", "ocp_15us_p.log")):
    t, vsw, vb, ip = carga(path)
    i_q1 = -ip                      # corriente de panel hacia el banco
    e = np.trapezoid(vsw * i_q1, t)     # energia instantanea en Q1
    print(f"\n{label}")
    print(f"  imax = {i_q1.max():.0f} A a t = {(t[i_q1.argmax()]-1e-3)*1e6:.1f} us")
    print(f"  energia acumulada = {e.max():.3f} J")
    print(f"  vds max = {vsw.max():.1f} V")
    print(f"  SOA a 100 V y 10 us (~1000 A): {'PASS' if i_q1.max() < 1000 else 'FAIL'}")
