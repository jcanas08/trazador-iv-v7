#!/usr/bin/env python3
"""Figuras de QA P1c: escenarios de costo, top de costo y composición del BOM."""
from __future__ import annotations

import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path("/home/jc/Projects/Trazador")
OUT = ROOT / "00_Gestion/qa_visual/p1c"
OUT.mkdir(parents=True, exist_ok=True)


def main():
    rows = list(csv.DictReader((ROOT / "07_Diseno_V7/BOM_V7_UNIFICADO.csv").open()))
    cost = list(csv.DictReader((ROOT / "07_Diseno_V7/COSTO_P1C_ESCENARIOS.csv").open()))

    # 1. escenarios
    fig, ax = plt.subplots(figsize=(8, 4.2))
    names = [c['escenario'].replace('_', ' ') for c in cost]
    vals = [float(c['total_placa_usd']) for c in cost]
    colors = ['#2a9d8f' if v <= 100 else '#e76f51' for v in vals]
    bars = ax.barh(names, vals, color=colors)
    ax.axvline(100, color='#264653', ls='--', lw=1.2, label='Techo 100 USD')
    for b, v in zip(bars, vals):
        ax.text(v + 1, b.get_y() + b.get_height() / 2, f'{v:.2f}', va='center', fontsize=9)
    ax.set_xlabel('USD por placa')
    ax.set_title('P1c · Escenarios de costo (5 placas)')
    ax.legend(loc='lower right')
    ax.set_xlim(0, max(vals) * 1.18)
    fig.tight_layout()
    fig.savefig(OUT / "costo_escenarios.png", dpi=160)
    plt.close(fig)

    # 2. top 15 costo
    top = []
    for r in rows:
        try:
            p = float(r['precio_q1_usd'] or 0)
        except ValueError:
            p = 0
        q = int(r['cantidad'])
        if p > 0 and r['montaje'] != 'COBRE':
            top.append((p * q, r['designador'], r['mpn']))
    top.sort(reverse=True)
    top = top[:15]
    fig, ax = plt.subplots(figsize=(8, 5))
    labels = [f"{t[1]}  {t[2]}" for t in top][::-1]
    vals = [t[0] for t in top][::-1]
    ax.barh(labels, vals, color='#457b9d')
    for i, v in enumerate(vals):
        ax.text(v + 0.02, i, f'{v:.2f}', va='center', fontsize=8)
    ax.set_xlabel('USD por placa (cantidad × precio q1)')
    ax.set_title('P1c · 15 líneas de mayor costo en el BOM')
    fig.tight_layout()
    fig.savefig(OUT / "costo_top15.png", dpi=160)
    plt.close(fig)

    # 3. composición
    from collections import Counter
    est = Counter(r['estado'] for r in rows)
    mont = Counter(r['montaje'] for r in rows)
    fig, axs = plt.subplots(1, 2, figsize=(9, 4))
    axs[0].bar(est.keys(), est.values(), color=['#2a9d8f', '#8d99ae', '#f4a261', '#e76f51'][:len(est)])
    axs[0].set_title('BOM por estado')
    axs[0].tick_params(axis='x', rotation=20)
    for i, (k, v) in enumerate(est.items()):
        axs[0].text(i, v + 1, str(v), ha='center', fontsize=9)
    axs[1].bar(mont.keys(), mont.values(), color=['#457b9d', '#a8dadc', '#e9c46a'][:len(mont)])
    axs[1].set_title('BOM por montaje')
    for i, (k, v) in enumerate(mont.items()):
        axs[1].text(i, v + 1, str(v), ha='center', fontsize=9)
    fig.suptitle('P1c · Composición del BOM unificado (136 líneas)')
    fig.tight_layout()
    fig.savefig(OUT / "bom_composicion.png", dpi=160)
    plt.close(fig)
    print("figuras en", OUT)


if __name__ == '__main__':
    main()
