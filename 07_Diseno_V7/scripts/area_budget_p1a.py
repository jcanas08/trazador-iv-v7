#!/usr/bin/env python3
"""Presupuesto de área P1a para la placa única P+S+C+X del Trazador V7.

Salida: area_budget_p1a.csv y tabla Markdown por stdout.
Las dimensiones son cotas de colocación (huella + ruteo local), no áreas de
silicio. El overhead global cubre ruteo, creepage, test points y bordes.
"""
import csv
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "area_budget_p1a.csv"

# bloque, zona, ancho_mm, alto_mm, nota
BLOCKS = [
    ("Entrada, fusible y TVS", "HV", 34, 30, "J_PANEL 7,62 mm; D1; opto de inversa; D_REV"),
    ("Shunt + AMC3301 (isla HGND_I)", "HV/ISO", 26, 22, "Shunt 2512 Kelvin; AMC3301 SOIC-16; ranura local"),
    ("Q1A/Q1B + disipador 2 K/W", "HV", 58, 40, "2x TO-247; snubber; R_G; kelvin de compuerta"),
    ("Banco 3x2200 uF/100 V", "HV", 80, 38, "Snap-in Ø22; TVS D2; bleed 4x100k"),
    ("Q2 + disipador", "HV", 40, 32, "TO-247; R_G; clamp"),
    ("RD externa (header)", "HV", 16, 22, "RXLG 200 W fuera de placa; J_RD"),
    ("Drivers CA-IS3211 + 2x B1212S", "HV/ISO", 48, 34, "Isla SRC_COM para Q1; UVLO; desacople"),
    ("Vbanco: divisor + AMC1311B", "ISO", 34, 28, "499k+499k+18k2; +3V3_ISO; filtro"),
    ("Vpanel: divisor + AMC1311B + B0303S", "ISO", 36, 30, "1M/18k2; atenuador 0,5; isla GND1_HV"),
    ("ADS131M04 + filtros + reloj", "CTRL", 40, 32, "TQFN; 8,192 MHz; 1k/10n; CAP 220n"),
    ("ESP32-S3 + cristal + RF + antena", "CTRL", 46, 44, "QFN-56; pi; SMA; keep-out 14x30"),
    ("USB-C + ESD + CC", "CTRL", 22, 18, "16 pines; USBLC6; 5V1"),
    ("Buck 3,3 V (LM5164)", "CTRL/HV", 28, 24, "100 V; 1 A; L 150 uH"),
    ("Buck 12 V (LM5164)", "CTRL/HV", 28, 24, "100 V; 0,3 A; L 100 uH"),
    ("LDO USB 5 V -> 3,3 V + OR", "CTRL", 16, 12, "Bring-up sin panel"),
    ("Headers TFT/microSD/RTC", "CTRL", 44, 24, "Módulos fuera de placa (D-021)"),
    ("Test points (22)", "TODO", 22, 16, "Distribuidos; 1,5 mm"),
]

OVERHEAD = 0.35          # ruteo, desacople, separación local
EDGE = 3.0               # keep-out de borde (mm)
SLOTS = [("Ranura isla HGND_I", 8, 30), ("Ranura isla SRC_COM", 8, 40),
         ("Banda HV/CTRL", 6, 220)]


def main():
    rows, total = [], 0.0
    for name, zone, w, h, note in BLOCKS:
        a = w * h
        total += a
        rows.append((name, zone, w, h, a, note))
    overhead = total * OVERHEAD
    slots = sum(w * h for _, w, h in SLOTS)
    need = total + overhead + slots
    with OUT.open("w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f, lineterminator="\n")
        wr.writerow(["bloque", "zona", "ancho_mm", "alto_mm", "area_mm2", "nota"])
        for r in rows:
            wr.writerow(r)
        wr.writerow(["OVERHEAD 35%", "", "", "", round(overhead, 0), "ruteo, creepage, desacople"])
        for name, w, h in SLOTS:
            wr.writerow([name, "ISO", w, h, w * h, "área restada"])
        wr.writerow(["TOTAL NECESARIO", "", "", "", round(need, 0), "sin borde"])

    print("| Bloque | Zona | mm | Área mm² |")
    print("|---|---|---:|---:|")
    for name, zone, w, h, a, note in rows:
        print(f"| {name} | {zone} | {w}x{h} | {a} |")
    print(f"| **Componentes** | | | **{total:.0f}** |")
    print(f"| Overhead 35 % | | | {overhead:.0f} |")
    print(f"| Ranuras y banda | | | {slots:.0f} |")
    print(f"| **Total necesario** | | | **{need:.0f}** |")
    for W, H in [(100, 150), (130, 180), (130, 200), (140, 200), (140, 220), (150, 230)]:
        usable = (W - 2 * EDGE) * (H - 2 * EDGE)
        print(f"| Contorno {W}x{H} | útil {usable:.0f} | margen {usable - need:+.0f} "
              f"({100 * (usable - need) / need:+.1f} %) |")


if __name__ == "__main__":
    main()
