#!/usr/bin/env python3
"""Migra los PDFs históricos de 06_Investigacion/2026-09_EstadoDelArte_V7/papers
a la biblioteca única (05_Biblioteca), creando fichas, catálogo y BibTeX.

Los nombres originales quedan como symlinks en la carpeta vieja para no romper
las referencias relativas de los informes de septiembre.
"""
from __future__ import annotations

import hashlib
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import biblioteca as B  # noqa: E402

ORIGEN = Path("/home/jc/Projects/Trazador/06_Investigacion/2026-09_EstadoDelArte_V7/papers")

# nombre_original -> (tipo, titulo, autores, anio, venue, volumen, numero, paginas, doi, uso, clave)
M = {
    "M_01_osti_nrel_iv_measurement_techniques.pdf": (
        "paper", "Photovoltaic I-V Curve Measurement Techniques",
        "Cox, C. H.; Warner, T. H.", "1982",
        "MIT Electric Power Systems Engineering Laboratory (DOE/ET/20279-215)", "", "", "29",
        "10.2172/6764879",
        "Origen del método capacitivo; base histórica de la topología del trazador.", "cox1982"),
    "M_02_openhardware_energies2017.pdf": (
        "paper", "Photovoltaic Device Performance Evaluation Using an Open-Hardware System and Standard Calibrated Laboratory Instruments",
        "Montes-Romero, Jesús; Piliougine, Michel; Muñoz, José Vicente; Fernández, Eduardo F.; de la Casa, Juan", "2017",
        "Energies", "10", "11", "1869", "10.3390/en10111869",
        "Clasificación de los cinco principios de polarización y validación contra patrones de laboratorio.", "montesromero2017"),
    "M_03_review_topologies_duran_electronics2021.pdf": (
        "paper", "A Review of I–V Tracers for Photovoltaic Modules: Topologies and Challenges",
        "Morales-Aragonés, José Ignacio; Dávila-Sacoto, Miguel; González, Luis G.; Alonso-Gómez, Víctor; Gallardo-Saavedra, Sara; Hernández-Callejo, Luis", "2021",
        "Electronics", "10", "11", "1283", "10.3390/electronics10111283",
        "Revisión maestra de topologías; justifica la elección capacitiva y la comparación de potencia disipada.", "morales2021review"),
    "M_04_whiterose.pdf": (
        "paper", "Design of a Portable Low-Cost I-V Curve Tracer for On-Line and In Situ Inspection of PV Modules",
        "De Riso, Monica; Dhimish, Mahmoud; Guerriero, Pierluigi; Daliento, Santolo", "2024",
        "Micromachines", "15", "7", "896", "10.3390/mi15070896",
        "Benchmark de arquitectura: carga lineal de doble rama y medición en línea; referencia de error <3 %.", "deriso2024"),
    "M_05_online_tracing_electronics2021.pdf": (
        "paper", "Low-Cost Electronics for Online I-V Tracing at Photovoltaic Module Level: Development of Two Strategies and Comparison between Them",
        "Morales-Aragonés, José Ignacio; Gallardo-Saavedra, Sara; Alonso-Gómez, Víctor; Sánchez-Pacheco, Francisco José; González, Miguel Angel; Martínez, Oscar; Muñoz-García, Miguel Angel; Alonso-García, María del Carmen; Hernández-Callejo, Luis", "2021",
        "Electronics", "10", "6", "671", "10.3390/electronics10060671",
        "Comparativa MOSFET vs capacitor a nivel de módulo; coste 80–90 % menor que comercial.", "morales2021online"),
    "M_06_lowcost_tracer_energies2020.pdf": (
        "paper", "Low-Cost I–V Tracer for PV Modules under Real Operating Conditions",
        "Cáceres, Manuel; Firman, Andrés; Montes-Romero, Jesús; González Mayans, Alexis Raúl; Vera, Luis Horacio; Fernández, Eduardo F.; de la Casa, Juan", "2020",
        "Energies", "13", "17", "4320", "10.3390/en13174320",
        "Dimensionamiento del banco capacitivo y análisis de error en condiciones reales.", "caceres2020"),
    "M_07_converter_tracers_energies2025.pdf": (
        "paper", "Comparison Study of Converter-Based I–V Tracers in Photovoltaic Power Systems for Outdoor Detection",
        "Xiao, Weidong", "2025",
        "Energies", "18", "14", "3818", "10.3390/en18143818",
        "Evidencia de que el rizado de los trazadores con convertidor degrada la precisión; respalda la carga capacitiva.", "xiao2025"),
    "M_08_correction_procedures_iipta2022.pdf": (
        "paper", "Correction Procedures for Temperature and Irradiance of Photovoltaic Modules: Determination of Series Resistance and Temperature Coefficients by Means of an Indoor Solar Flash Test Device",
        "Luciani, Silvia; Coccia, Gianluca; Tomassetti, Sebastiano; Pierantozzi, Mariano; Di Nicola, Giovanni", "2021",
        "Tecnica Italiana – Italian Journal of Engineering Science", "65", "2-4", "264-270", "10.18280/ti-ijes.652-419",
        "Determinación experimental de Rs' y κ' para IEC 60891 con flash solar.", "luciani2021"),
    "M_09_inductor_iv_tracer.pdf": (
        "paper", "Inductor Based I-V Curve Tracer for Photovoltaic Panels",
        "Borekci, S.; Acar, N. C.", "2023",
        "Research Square (preprint)", "", "", "",
        "10.21203/rs.3.rs-2791207/v1",
        "Topología inductiva alternativa a la capacitiva; se revisa como contraste de arquitectura.", "borekci2023"),
    "P_single-diode-extraction_Energies2023.pdf": (
        "paper", "Extraction of Single Diode Model Parameters of Solar Cells and PV Modules by Combining an Intelligent Optimization Algorithm with Simplified Explicit Equation Based on Lambert W Function",
        "Li, Jianing; Qin, Cheng; Yang, Chen; Ai, Bin", "2023",
        "Energies", "16", "14", "5425", "10.3390/en16145425",
        "Extracción de los cinco parámetros del modelo un diodo en PC (no en el MCU).", "li2023"),
    "P_shading-fault-IV_Fadhel2019_HAL.pdf": (
        "paper", "PV Shading Fault Detection and Classification Based on I-V Curve Using Principal Component Analysis: Application to Isolated PV System",
        "Fadhel, Siwar; Delpha, Claude; Diallo, Demba; Bahri, I.; Migan-Dubois, Anne; Trabelsi, Mohamed; Mimouni, Mohamed Faouzi", "2019",
        "Solar Energy (preprint HAL-01970593)", "", "", "",
        "10.1016/j.solener.2019.01.041",
        "Firmas de sombreado y clasificación por PCA sobre la curva I-V.", "fadhel2019"),
    "P_MPPT-PO-improvement_Brunel.pdf": (
        "paper", "Performance Improvement of Perturb and Observe Maximum Power Point Tracking Technique for Solar PV Applications",
        "Anya, Ihechiluru Fortune; Saha, Chitta; Ahmed, Hafiz; Huda, M. N.; Rajbhandari, Sujan", "2021",
        "Brunel University London (repositorio BURA)", "", "", "",
        "",
        "Limitaciones del P&O clásico frente al barrido completo; contexto de comparación MPPT.", "anya2021"),
    "P_IEC60891-comparison_Energies2024.pdf": (
        "paper", "Comparative of IEC 60891 and Other Procedures for Temperature and Irradiance Corrections to Measured I–V Characteristics of Photovoltaic Devices",
        "Piliougine, Michel; Sánchez-Friera, Paula; Spagnuolo, Giovanni", "2024",
        "Energies", "17", "3", "566", "10.3390/en17030566",
        "Fuente principal del algoritmo de corrección a STC (Procedimiento 1).", "piliougine2024"),
    "P_PID-degradation_Materials2022.pdf": (
        "paper", "Impact Analysis of Potential Induced Degradation on Crystalline Silicon Solar Cell Performance by Correlating Practical Diagnosis with MATLAB Simulation",
        "Hasan, Abdulwahab A. Q.; Alkahtani, Ammar Ahmed; Islam, Mohammad Aminul; Alsariera, Yazan A.; Sathiswary, Santhiran; Kassim, Nabilah M.; Hossain, Mohammad Ismail; Ishikawa, Yasuaki", "2022",
        "Materials", "15", "22", "8056", "10.3390/ma15228056",
        "Firma de PID en la curva: caída de FF y colapso de Rsh.", "hasan2022"),
    "R_applsci2025_arduino_iv_tracer.pdf": (
        "paper", "A Low-Cost Arduino-Based I–V Curve Tracer with Automated Load Switching for PV Panel Characterization",
        "Machado, Pedro Leineker Ochoski; Fachini, Luis V. Gulineli; Tiuman, Erich T.; Barchi, Tathiana M.; Stevan Jr., Sergio L.; Siqueira, Hugo V.; Szmoski, Romeu M.; Alves, Thiago Antonini", "2025",
        "Applied Sciences", "15", "15", "8186", "10.3390/app15158186",
        "Protocolo de validación publicable: MAPE 4,4 % contra datasheet, banco resistivo conmutado <100 USD.", "machado2025"),
    "R_sensors2021_iot_iv_tracer.pdf": (
        "paper", "Configurable IoT Open-Source Hardware and Software I-V Curve Tracer for Photovoltaic Generators",
        "González, Isaías; Portalo, José María; Calderón, Antonio José", "2021",
        "Sensors", "21", "22", "7650", "10.3390/s21227650",
        "Arquitectura IoT madura (MQTT/Modbus/Grafana); referencia para la telemetría de V8.", "gonzalez2021"),
    "R_ivswinger2_design.pdf": (
        "paper", "IV Swinger 2 — Design Document",
        "Satterlee, Chris", "2017",
        "Proyecto abierto (GitHub csatt/IV_Swinger)", "", "", "190",
        "",
        "Diseño abierto más replicado; referencia de UX, protecciones y documentación de 190 páginas.", "satterlee2017"),
    "D_INA219_datasheet_TI.pdf": (
        "datasheet", "INA219: Zero-Drift, Bidirectional Current/Power Monitor With I2C Interface",
        "Texas Instruments", "2015", "Texas Instruments (SBOS448G)", "", "", "",
        "",
        "Sensor del diseño previo a la V5; comparativa de exactitud con INA228.", "tiina219"),
    "D_INA228_datasheet_TI.pdf": (
        "datasheet", "INA228: 85-V, 20-Bit, Ultra-Precise Power/Energy/Charge Monitor With I2C Interface",
        "Texas Instruments", "2022", "Texas Instruments (SLYS021A)", "", "", "",
        "",
        "Sensor del V6 y candidato del V7; fuente de LSB, calibración y límites de bus.", "tiina228"),
}

# duplicados exactos -> nombre canónico
DUP = {
    "R_energies2025_converter_tracers.pdf": "M_07_converter_tracers_energies2025.pdf",
}

# versiones alternativas de la misma obra (contenido distinto) -> (canónico, sufijo)
VERSIONES = {
    "P_lowcost-IV-tracer_Micromachines2024.pdf": ("M_04_whiterose.pdf", "b"),
    "R_micromachines2024_online_iv_tracer.pdf": ("M_04_whiterose.pdf", "b"),
}


def main():
    B.FICHAS.mkdir(parents=True, exist_ok=True)
    hashes = {}
    for p in sorted(ORIGEN.glob("*.pdf")):
        hashes.setdefault(B.sha256(p), []).append(p.name)

    # IDs por tipo, en orden estable
    contador = {"paper": 0, "datasheet": 0, "norma": 0, "otro": 0}
    canon = {}
    for nombre, datos in M.items():
        tipo = datos[0]
        contador[tipo] += 1
        fid = f"{B.PREFIJO[tipo]}-{contador[tipo]:04d}"
        canon[nombre] = fid

    for nombre, datos in M.items():
        (tipo, titulo, autores, anio, venue, vol, num, pags, doi, uso, clave) = datos
        src = ORIGEN / nombre
        if not src.exists():
            print(f"[aviso] no existe {nombre}")
            continue
        fid = canon[nombre]
        dst = B.destino_pdf(tipo, fid, autores, anio, titulo)
        if not dst.exists():
            shutil.copy2(src, dst)
        ficha = {
            "id": fid, "tipo": tipo, "titulo": titulo, "autores": autores, "anio": anio,
            "venue": venue, "volumen": vol, "numero": num, "paginas": pags, "doi": doi,
            "url": (f"https://doi.org/{doi}" if doi else ""),
            "archivo": str(dst.relative_to(B.BASE)), "sha256": B.sha256(dst),
            "paginas_pdf": B.pdf_paginas(dst) or "", "estado": "verificado",
            "agregado": "2026-11-09", "uso": uso, "clave": clave,
        }
        B.escribir_ficha(ficha)
        print(f"{fid}  {nombre} -> {dst.name}")

    # copia de la versión alternativa de De Riso (10 pp) junto a la completa
    for nombre, (base, sufijo) in VERSIONES.items():
        src = ORIGEN / nombre
        if not src.exists():
            continue
        datos = M[base]
        dst = B.destino_pdf(datos[0], canon[base] + sufijo, datos[2], datos[3], datos[1] + " (version corta)")
        if not dst.exists():
            shutil.copy2(src, dst)
        # registrar la versión en la ficha canónica
        ficha_path = B.FICHAS / f"{canon[base]}.md"
        if ficha_path.exists():
            f = B.leer_ficha(ficha_path)
            otras = f.get("otras_versiones", "")
            entrada = str(dst.relative_to(B.BASE))
            if entrada not in otras:
                f["otras_versiones"] = (otras + "; " + entrada).strip("; ")
                B.escribir_ficha(f)
        print(f"{canon[base]}{sufijo}  {nombre} -> {dst.name} (versión alternativa)")

    # symlinks de compatibilidad en la carpeta vieja
    for p in sorted(ORIGEN.glob("*.pdf")):
        nombre = p.name
        if nombre in canon:
            destino = B.BASE / B.destino_pdf(
                M[nombre][0], canon[nombre], M[nombre][2], M[nombre][3], M[nombre][1]
            ).relative_to(B.BASE)
        elif nombre in DUP:
            base = DUP[nombre]
            destino = B.BASE / B.destino_pdf(
                M[base][0], canon[base], M[base][2], M[base][3], M[base][1]
            ).relative_to(B.BASE)
        elif nombre in VERSIONES:
            base, sufijo = VERSIONES[nombre]
            destino = B.BASE / B.destino_pdf(
                M[base][0], canon[base] + sufijo, M[base][2], M[base][3], M[base][1] + " (version corta)"
            ).relative_to(B.BASE)
        else:
            print(f"[aviso] sin mapping: {nombre}")
            continue
        p.unlink()
        p.symlink_to(destino)

    B.reindexar()
    print("\nDuplicados detectados por hash:")
    for h, nombres in hashes.items():
        if len(nombres) > 1:
            print("  " + " == ".join(nombres))


if __name__ == "__main__":
    main()
