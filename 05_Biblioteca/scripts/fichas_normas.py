#!/usr/bin/env python3
"""Crea las fichas de las normas IEC aplicables (sin PDF: son paywall).
La biblioteca las lista igual para que ninguna cita quede sin trazabilidad."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import biblioteca as B  # noqa: E402

NORMAS = [
    ("IEC 60904-1:2020", "Photovoltaic devices – Part 1: Measurement of photovoltaic current-voltage characteristics", "2020",
     "Procedimiento de medida I-V. Exige documentar el error capacitivo del barrido (≤0,5 %, verificado al doble de velocidad) y las condiciones de medida.",
     "iec60904_1"),
    ("IEC 60904-3:2019", "Photovoltaic devices – Part 3: Measurement principles for terrestrial photovoltaic (PV) solar devices with reference spectral irradiance data", "2019",
     "Define el espectro de referencia AM1.5G y las condiciones STC (1000 W/m², 25 °C) usadas en la corrección.",
     "iec60904_3"),
    ("IEC 60904-10:2022", "Photovoltaic devices – Part 10: Methods of linear dependence and linearity measurements", "2022",
     "Linealidad de la respuesta con la irradiancia; base para justificar el uso de la celda de referencia.",
     "iec60904_10"),
    ("IEC 61829:2015", "Photovoltaic (PV) array – On-site measurement of current-voltage characteristics", "2015",
     "Norma específica de medición en campo: exactitud ±1 % de Voc e Isc, sensado en terminales (4 hilos), registro de G y T, análisis de incertidumbre.",
     "iec61829"),
    ("IEC 60891:2021", "Photovoltaic devices – Procedures for temperature and irradiance corrections to measured I-V characteristics", "2021",
     "Procedimientos 1, 2 y 3 de traslado a STC; el proyecto implementa el Procedimiento 1 en PC.",
     "iec60891"),
    ("IEC 62446-1:2016+AMD1:2018", "Photovoltaic (PV) systems – Requirements for testing, documentation and maintenance – Part 1: Grid connected systems – Documentation, commissioning tests and inspection", "2018",
     "Comisionado y documentación; la curva I-V es evidencia del acta.",
     "iec62446"),
    ("IEC 61724-1:2021", "Photovoltaic system performance – Part 1: Monitoring", "2021",
     "Clases de exactitud de monitorización; referencia para la metrología de irradiancia y temperatura.",
     "iec61724"),
    ("IEC 61010-1:2010+AMD1:2016", "Safety requirements for electrical equipment for measurement, control, and laboratory use – Part 1: General requirements", "2016",
     "Seguridad del equipo de medida: distancias, categoría de medida, aislamiento a 100 V DC.",
     "iec61010"),
]


def main():
    existentes = {f.get("clave") for f in B.recolectar()}
    n = len([f for f in B.recolectar() if f.get("tipo") == "norma"])
    for titulo, desc, anio, uso, clave in NORMAS:
        if clave in existentes:
            print(f"ya existe: {clave}")
            continue
        n += 1
        ficha = {
            "id": f"N-{n:04d}", "tipo": "norma", "titulo": titulo, "autores": "International Electrotechnical Commission",
            "anio": anio, "venue": "IEC", "doi": "", "url": "https://webstore.iec.ch/",
            "archivo": "", "sha256": "", "estado": "solo-referencia (paywall)",
            "agregado": "2026-11-09", "uso": uso, "clave": clave,
        }
        B.escribir_ficha(ficha)
        print(f"{ficha['id']}  {titulo}")
    B.reindexar()


if __name__ == "__main__":
    main()
