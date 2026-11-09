#!/usr/bin/env python3
"""Descarga y verifica datasheets del Trazador I-V (V6/V7).

Estrategia por componente:
  1. API wmsc de LCSC por C-number -> pdfUrl
  2. Página de producto LCSC (scrape de pdfUrl)
  3. URL directa de fabricante / distribuidor (lista curada)
Se valida %PDF y tamaño > 20 KB; se archiva en anexos/datasheets/.
"""
import concurrent.futures as cf
import csv
import json
import os
import re
import subprocess
import sys
import time

BASE = "/home/jc/Projects/Trazador/08_Informes/2026-11_Informe_V6_V7"
OUTDIR = os.path.join(BASE, "anexos", "datasheets")
BUILD = os.path.join(BASE, "build")
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"

# designador, parte, fabricante, funcion, lcsc, url_producto, [urls directas fallback]
COMPONENTS = [
    # ---------------- V6 ----------------
    dict(designador="U1", parte="XIAO ESP32-C3", fabricante="Seeed Studio",
         funcion="MCU principal V6 (ESP32-C3, WiFi/BLE, USB-C)", lcsc="",
         producto="https://www.seeedstudio.com/Seeed-XIAO-ESP32C3-p-5431.html",
         fallback=["https://files.seeedstudio.com/Bazaar/product_pdf/113991054.pdf",
                   "https://files.seeedstudio.com/wiki/Seeed-Studio-XIAO-ESP32/esp32-c3_datasheet.pdf"]),
    dict(designador="U10", parte="INA228AIDGSR", fabricante="Texas Instruments",
         funcion="Monitor de bus 85 V, 20 bit, I2C (V/I/P/E)", lcsc="C2887910",
         producto="https://www.lcsc.com/product-detail/C2887910.html", fallback=[]),
    dict(designador="U9", parte="ISO1540DR", fabricante="Texas Instruments",
         funcion="Aislador I2C bidireccional (2.5 kVrms)", lcsc="C179739",
         producto="https://www.lcsc.com/product-detail/C179739.html", fallback=[]),
    dict(designador="U12-U13", parte="PC817X2CSP9F", fabricante="Sharp",
         funcion="Optoacoplador de aislamiento (2 canales)", lcsc="C66405",
         producto="https://www.lcsc.com/product-detail/C66405.html", fallback=[]),
    dict(designador="K1-K2", parte="G3F-12MV3", fabricante="Omron (LCSC: STEIPU)",
         funcion="Relé de conmutación de carga 12 V", lcsc="C771743",
         producto="https://www.lcsc.com/product-detail/C771743.html", fallback=[],
         nota="LCSC asigna marca STEIPU a este G3F-12MV3 (no Omron); verificar fabricante real"),
    dict(designador="Q1-Q2", parte="IRF630N", fabricante="Infineon",
         funcion="MOSFET N 200 V / 9.3 A (D2PAK)", lcsc="C520651",
         producto="https://www.lcsc.com/product-detail/C520651.html", fallback=[]),
    dict(designador="U14", parte="CD294 6800uF 63V", fabricante="KNSCHA",
         funcion="Condensador electrolítico de bulk 6800 µF / 63 V", lcsc="C3975295",
         producto="https://www.lcsc.com/product-detail/C3975295.html", fallback=[]),
    dict(designador="U6", parte="L7812CV", fabricante="STMicroelectronics",
         funcion="Regulador lineal 12 V / 1.5 A", lcsc="C2914",
         producto="https://www.lcsc.com/product-detail/C2914.html", fallback=[]),
    dict(designador="U7", parte="LM5164DDAR", fabricante="Texas Instruments",
         funcion="Convertidor buck 100 V / 1 A", lcsc="C477928",
         producto="https://www.lcsc.com/product-detail/C477928.html", fallback=[]),
    dict(designador="U8", parte="B0303S-1WR3", fabricante="RLT",
         funcion="DC-DC aislado 3.3 V / 1 W", lcsc="C5358212",
         producto="https://www.lcsc.com/product-detail/C5358212.html", fallback=[]),
    dict(designador="U2", parte="XB5353A", fabricante="XySemi",
         funcion="Protección de batería Li-ion (SOT-23-5)", lcsc="C80628",
         producto="https://www.lcsc.com/product-detail/C80628.html", fallback=[]),
    dict(designador="U5", parte="BQ27421YZFR-G1A", fabricante="Texas Instruments",
         funcion="Fuel gauge de batería Li-ion (I2C)", lcsc="C139621",
         producto="https://www.lcsc.com/product-detail/C139621.html", fallback=[]),
    dict(designador="U3", parte="HS96L03W2C03", fabricante="HS",
         funcion="Display OLED 0.96\" 128x64 I2C", lcsc="C5248080",
         producto="https://www.lcsc.com/product-detail/C5248080.html", fallback=[]),
    dict(designador="U4", parte="SD-002", fabricante="SOFNG",
         funcion="Zócalo microSD (SMD)", lcsc="C116683",
         producto="https://www.lcsc.com/product-detail/C116683.html", fallback=[]),
    dict(designador="U11", parte="PCSR2512BR010M6", fabricante="RESI",
         funcion="Shunt de precisión 10 mΩ / 2512", lcsc="C23067428",
         producto="https://www.lcsc.com/product-detail/C23067428.html", fallback=[]),
    dict(designador="F1", parte="Polyfuse 1206", fabricante="genérico (Littelfuse 1206L)",
         funcion="Fusible rearmable PTC 1206 (genérico, sin MPN)", lcsc="",
         producto="https://www.littelfuse.com/series/1206l.html",
         fallback=["https://farnell.com/datasheets/3767642.pdf"],
         nota="F1 es PTC 1206 genérico sin MPN; datasheet de familia Littelfuse 1206L"),
    dict(designador="BT1", parte="1042 Keystone", fabricante="Keystone Electronics",
         funcion="Portapilas 18650 SMD", lcsc="C5249310",
         producto="https://keyelco.com/product.cfm/product_id/918",
         fallback=["https://prod-parts-data.s3.amazonaws.com/1049/datasheet/1_1049-Keystone-datasheet-15715022.pdf"],
         nota="C5249310 sin pdfUrl y página LCSC no disponible; datasheet catálogo Keystone M60.2 p.17 (CAT. NO. 1042)"),
    # ---------------- V7 ----------------
    dict(designador="DISP-TFT", parte="HS24S010B", fabricante="HS",
         funcion="TFT 2.4\" 320x240 SPI ST7789", lcsc="C5329587",
         producto="https://www.lcsc.com/product-detail/C5329587.html", fallback=[]),
    dict(designador="U-RTC", parte="FRTC1337S", fabricante="Nyfea",
         funcion="RTC I2C con 2 alarmas y SQW", lcsc="C42413383",
         producto="https://www.lcsc.com/product-detail/C42413383.html", fallback=[]),
    dict(designador="K-HV1", parte="HF105F", fabricante="Hongfa",
         funcion="Relé de potencia 30 A (V7)", lcsc="C2976768",
         producto="https://www.lcsc.com/product-detail/C2976768.html", fallback=[]),
    dict(designador="K-HV2", parte="HF49FD", fabricante="Hongfa",
         funcion="Relé 5 A (V7)", lcsc="C28975",
         producto="https://www.lcsc.com/product-detail/C28975.html", fallback=[]),
    dict(designador="K-SIG", parte="HFD4", fabricante="Hongfa",
         funcion="Relé de señal (V7)", lcsc="C124871",
         producto="https://www.lcsc.com/product-detail/C124871.html", fallback=[]),
    dict(designador="TVS1", parte="SMBJ90A", fabricante="Vishay",
         funcion="TVS unidireccional 600 W / 90 V (SMB)", lcsc="",
         producto="https://www.vishay.com/en/product/SMBJ90A/",
         fallback=["https://www.vishay.com/docs/88392/smbj.pdf"],
         nota="datasheet de serie SMBJ5.0A–SMBJ188A (incluye SMBJ90A)"),
    dict(designador="S-G", parte="BPW34", fabricante="Vishay",
         funcion="Fotodiodo PIN (referencia de irradiancia)", lcsc="C85128",
         producto="https://www.lcsc.com/product-detail/C85128.html", fallback=[]),
    dict(designador="S-T", parte="NTC 10K 0603", fabricante="Murata (sustituto)",
         funcion="Sensor de temperatura NTC 10 kΩ B=3380 (backsheet)", lcsc="C13564",
         producto="https://www.lcsc.com/product-detail/C13564.html", fallback=[],
         nota="C13879 (NTC 10K) ya no disponible en LCSC; sustituido por C13564 Murata NCP18XH103F03RB 10k 0603; catálogo Murata R44E"),
    dict(designador="U-MCU", parte="XIAO ESP32-S3", fabricante="Seeed Studio",
         funcion="MCU principal V7 (ESP32-S3, WiFi/BLE)", lcsc="",
         producto="https://www.seeedstudio.com/XIAO-ESP32S3-p-5627.html",
         fallback=["https://files.seeedstudio.com/Bazaar/product_pdf/113991114.pdf",
                   "https://files.seeedstudio.com/Bazaar/product_pdf/100092361.pdf"]),
    dict(designador="U-ISO-I", parte="AMC3301DWER", fabricante="Texas Instruments",
         funcion="Amplificador aislado reforzado para shunt (canal I)", lcsc="C2869778",
         producto="https://www.lcsc.com/product-detail/C2869778.html", fallback=[]),
    dict(designador="U-ADC", parte="ADS131M04IPWR", fabricante="Texas Instruments",
         funcion="ADC sigma-delta 24 bit, 4 canales", lcsc="C2862562",
         producto="https://www.lcsc.com/product-detail/C2862562.html", fallback=[]),
    dict(designador="U-ISODIG", parte="ISO7741DWR", fabricante="Texas Instruments",
         funcion="Aislador digital 4 canales (SPI/GPIO)", lcsc="C571196",
         producto="https://www.lcsc.com/product-detail/C571196.html", fallback=[]),
    dict(designador="U-DCDC5", parte="B0505S-1WR3", fabricante="HI-LINK",
         funcion="DC-DC aislado 5 V / 1 W", lcsc="C5183119",
         producto="https://www.lcsc.com/product-detail/C5183119.html", fallback=[],
         nota="datasheet de serie HLK-B_S-1WR3 (imagen); cubre B0505S-1WR3 pero no individualiza el modelo"),
    dict(designador="U-DCDC12", parte="B1212S-1WR3", fabricante="YLPTEC",
         funcion="DC-DC aislado 12 V / 1 W", lcsc="C3031174",
         producto="https://www.lcsc.com/product-detail/C3031174.html", fallback=[]),
    dict(designador="U-GATE", parte="TLP5702", fabricante="Toshiba",
         funcion="Driver de compuerta aislado (opto)", lcsc="C163201",
         producto="https://www.lcsc.com/product-detail/C163201.html", fallback=[]),
]


def curl(url, out, timeout=120):
    """Descarga con curl siguiendo redirecciones. Devuelve (status, efectivo, bytes, error)."""
    p = subprocess.run([
        "curl", "-L", "-sS", "--max-time", str(timeout), "-A", UA,
        "-H", "Accept: application/pdf,*/*",
        "-o", out, "-w", "%{http_code}|%{url_effective}|%{size_download}",
        url,
    ], capture_output=True, text=True)
    if p.returncode != 0:
        return ("000", url, 0, p.stderr.strip()[:160])
    parts = p.stdout.strip().split("|")
    if len(parts) != 3:
        return ("000", url, 0, "salida curl inesperada")
    st, eff, size = parts
    return (st, eff, int(float(size or 0)), "")


def valid_pdf(path):
    try:
        if os.path.getsize(path) <= 20480:
            return False
        with open(path, "rb") as f:
            head = f.read(1024)
        return b"%PDF" in head
    except OSError:
        return False


def lcsc_pdf_url(code):
    url = f"https://wmsc.lcsc.com/ftps/wm/product/detail?productCode={code}"
    p = subprocess.run(["curl", "-s", "--max-time", "25", "-A", UA, url],
                       capture_output=True, text=True)
    try:
        d = json.loads(p.stdout)
        r = d.get("result") or {}
        return (r.get("pdfUrl") or "").strip(), r.get("productModel"), r.get("brandNameEn")
    except Exception:
        return "", None, None


def scrape_product_page(code):
    url = f"https://www.lcsc.com/product-detail/{code}.html"
    p = subprocess.run(["curl", "-sL", "--max-time", "35", "-A", UA, url],
                       capture_output=True, text=True)
    m = re.search(r'"(pdfUrl|pdf_url)"\s*:\s*"([^"]+)"', p.stdout)
    if m:
        return m.group(2).replace("\\/", "/")
    m = re.search(r'https://datasheet\.lcsc\.com/datasheet/pdf/[0-9a-f]+\.pdf[^"\'\s<>]*', p.stdout)
    return m.group(0) if m else ""


def safe_name(des, part):
    s = f"{des}_{part}"
    s = s.replace("/", "-").replace("\\", "-").replace(" ", "_")
    s = re.sub(r'[<>:"|?*]', "", s)
    s = re.sub(r"_+", "_", s)
    return s + ".pdf"


def process(c):
    os.makedirs(OUTDIR, exist_ok=True)
    fname = safe_name(c["designador"], c["parte"])
    path = os.path.join(OUTDIR, fname)
    notes = []
    if c.get("nota"):
        notes.append(c["nota"])
    candidates = []
    lcsc_note = ""

    if c["lcsc"]:
        pdfurl, model, brand = lcsc_pdf_url(c["lcsc"])
        if pdfurl:
            candidates.append((pdfurl, f"LCSC API {c['lcsc']} ({model}/{brand})"))
            if model and model.replace(" ", "").upper() not in c["parte"].replace(" ", "").upper():
                lcsc_note = f"LCSC {c['lcsc']} = {model} ({brand})"
        else:
            notes.append(f"LCSC {c['lcsc']} sin pdfUrl en API")
    for i, u in enumerate(c.get("fallback", [])):
        candidates.append((u, "fabricante/distribuidor" if i == 0 else "fallback"))

    # último recurso: scrape de la página de producto
    if c["lcsc"] and not any("LCSC API" in o for _, o in candidates):
        u = scrape_product_page(c["lcsc"])
        if u:
            candidates.append((u, "LCSC página producto"))

    if lcsc_note:
        notes.insert(0, lcsc_note)

    for url, origin in candidates:
        st, eff, size, err = curl(url, path)
        if st == "200" and valid_pdf(path):
            return dict(c, url_producto=c.get("producto", ""), url_datasheet=eff, http_status=st,
                        archivo_local=os.path.relpath(path, BASE),
                        bytes=os.path.getsize(path),
                        notas="; ".join(notes + [f"fuente: {origin}"]))
        notes.append(f"falló {origin}: HTTP {st} {err}".strip())
        if os.path.exists(path):
            os.remove(path)

    # rescate: PDF local ya existente en el proyecto KiCad
    local = c.get("local_pdf")
    if local and os.path.exists(local) and valid_pdf(local):
        import shutil
        shutil.copy2(local, path)
        return dict(c, url_datasheet=c.get("local_url", "archivo local del proyecto"),
                    http_status="local",
                    archivo_local=os.path.relpath(path, BASE),
                    bytes=os.path.getsize(path),
                    notas="; ".join(notes + ["copiado de PDF local del proyecto KiCad"]))

    return dict(c, url_datasheet="", http_status="FALLO", archivo_local="", bytes=0,
                notas="; ".join(notes) or "sin fuente")


def main():
    os.makedirs(OUTDIR, exist_ok=True)
    rows = []
    with cf.ThreadPoolExecutor(max_workers=4) as ex:
        for r in ex.map(process, COMPONENTS):
            rows.append(r)
            print(f"{r['designador']:10s} {str(r['http_status']):5s} {r['bytes']:>9d}  {r['parte']}")
    out = os.path.join(BUILD, "componentes_links.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["designador", "parte", "fabricante", "funcion", "lcsc",
                                          "url_datasheet", "url_producto", "http_status",
                                          "archivo_local", "bytes", "notas"])
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in w.fieldnames})
    print(f"\nCSV: {out}  ({len(rows)} filas)")
    ok = sum(1 for r in rows if r["http_status"] == "200")
    print(f"Descargados OK: {ok}/{len(rows)}")


if __name__ == "__main__":
    main()
