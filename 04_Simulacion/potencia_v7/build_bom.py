#!/usr/bin/env python3
"""Construye BOM_POTENCIA_V7.csv desde el cache LCSC y calcula el costo."""
import csv
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
CACHE = json.load(open(os.path.join(BASE, "resultados", "lcsc_cache.json")))
OUT = os.path.expanduser("~/Projects/Trazador/07_Diseno_V7/BOM_POTENCIA_V7.csv")

# bloque, designador, funcion, descripcion, mpn, lcsc, qty, alternativa
ROWS = [
 ("P1", "F1", "Fusible de entrada", "Fusible 30 A 600 V DC, 10x38 mm, fast-acting", "KLKD030.T", "C142957", 1,
  "0SPF030.HXR C315888 (sin stock); DigiKey KLKD030"),
 ("P1", "J_PANEL,J_RD", "Bornes de potencia", "Bornera 2P 7.62 mm, 30 A / 300 V", "DB910-7.62-2P-GN-S", "C395876", 2,
  "XY636-7.62-2P C557969"),
 ("P1", "J_PWR", "Entrada de alimentacion", "Bornera 3P 7.62 mm, 30 A / 300 V", "DB910-7.62-3P-GN-S", "C395877", 1,
  "DB910-7.62-4P C430614"),
 ("P1", "D1,D2", "TVS de entrada y de banco", "TVS 110 VWM 177 V clamp, 1.5 kW, SMC", "SMCJ110A", "C2990111", 2,
  "SMCJ110A C4154636 (TWGMC, stock 375)"),
 ("P1", "D_REV", "Clamp de polaridad inversa", "Schottky dual 30 A 200 V, TO-220 (2 mitades en paralelo)", "MBR30200CT", "C7502759", 1,
  "MBR30200FCT C53238111"),
 ("P1", "U13", "Detector de polaridad inversa", "Optoacoplador 5 kV, SMD-4", "LTV-817S-TA1-C", "C109227", 1,
  "LTV-817S-TA1-B C109226"),
 ("P1", "R_OPTO", "Serie del LED del opto", "22 kOhm 2 W 2512, 200 V", "CRH2512F22K0E04Z", "C175352", 1,
  "CRCW251222K0FKEG"),
 ("P1", "D_OPTO", "Proteccion inversa del LED", "1N4148W SOD-123", "1N4148W", "C81598", 1,
  "1N4148WS C2128"),
 ("P2", "Q1A,Q1B", "Corte bidireccional", "MOSFET N 150 V 171 A 5.9 mOhm TO-247", "IRFP4568PBF", "C2920", 2,
  "IPP200N15N3 G (150 V, 3.8 mOhm, verificar SOA)"),
 ("P2", "U6A,U6B", "Drivers de compuerta", "Driver aislado 5.7 kVrms, 5/6 A, UVLO 8 V, SOIC-6", "CA-IS3211VBJ", "C7422552", 2,
  "SiLM5350MBDCM (verificar)"),
 ("P2", "PS1A,PS1B", "Alimentacion aislada de drivers", "DC-DC 12 V/12 V 1 W 1.5 kV, SIP-4", "B1212S-1WR3", "C474031", 2,
  "B1212S-1WR3 C55111136 (ReSine)"),
 ("P3", "C1,C2,C3", "Banco capacitivo", "Electrolitico 2200 uF/100 V 105 C snap-in", "RGA222M2ABK-2245", "C134576", 3,
  "Nichicon UBY2A222MHL (Mouser, fuera de LCSC)"),
 ("P3", "R_BLEED", "Bleed permanente", "100 kOhm 1206 1% 250 mW (4 en paralelo = 25 kOhm)", "1206W4F1003T5E", "C17900", 4,
  "RC1206FR-07100KL"),
 ("P4", "RD", "Resistencia de descarga", "33 Ohm 200 W chassis, RXLG, +-5%", "RXLG-200W-33R-J", "C47278851", 1,
  "RX24-200W-33R-J (Hongda, verificar stock)"),
 ("P4", "Q2", "Interruptor de descarga", "MOSFET N 200 V 30 A 75 mOhm TO-247", "IRFP250NPBF", "C2580", 1,
  "IRF640N (200 V, 180 mOhm, TO-220)"),
 ("P5", "R_G_ON", "Resistencia de encendido", "10 Ohm 0603 1%", "0603WAF100JT5E", "C22859", 2,
  "0603WAF100JT5E"),
 ("P5", "R_G_OFF,R_LED", "Apagado lento y LED de driver", "220 Ohm 0402 1% (2 en paralelo = 110 Ohm en Q1 + 2 LED)", "0402WGF2200TCE", "C25091", 4,
  "0402WGF2200TCE"),
 ("P5", "R_GS", "Pull-down de compuerta", "10 kOhm 0402 1%", "0402WGF1002TCE", "C25744", 2,
  "0402WGF1002TCE"),
 ("P5", "D_G", "Diodo de apagado rapido", "BAT54WS SOD-323", "BAT54WS-7-F", "C124205", 2,
  "BAT54W C7502705"),
 ("P5", "C_DEC", "Desacople 100 nF", "100 nF 16 V X7R 0402", "CL05B104KO5NNNC", "C1525", 12,
  "CL05B104KO5NNNC"),
 ("P5", "C_BULK", "Bulk 10 uF", "10 uF 25 V X5R 0805", "CL21A106KAYNNNE", "C15850", 8,
  "CL21A106KAYNNNE"),
 ("P5", "C_1U", "Desacople 1 uF", "1 uF 50 V X5R 0603", "CL10A105KB8NNNC", "C15849", 4,
  "CL10A105KB8NNNC"),
 ("P6", "R_SN", "Snubber de Q1", "10 Ohm 2 W 2512 250 V", "HoCR2512-2W-10R-5%", "C5123625", 1,
  "2x18 Ohm 1 W C2934052 en paralelo"),
 ("P6", "C_SN", "Snubber de Q1", "10 nF 630 V film, paso 7.5 mm", "MPE103J2J07AJ22600", "C506848", 1,
  "10 nF 250 V X7R 1808 C20539440"),
 ("P7", "U3B", "Canal de Vbanco", "Amplificador aislado 0-2 V, 1 GOhm, grado B, SOIC-8", "AMC1311BDWVR", "C783598", 1,
  "AMC1311BQDWVR (verificar)"),
 ("P7", "U16", "Alimentacion aislada de U3B", "DC-DC 3.3 V/3.3 V 1 W 1.5 kV, SIP-4", "B0303S-1WR3", "C7465185", 1,
  "B0303S-1WR3"),
 ("P7", "R_DIV3A,R_DIV3B", "Divisor de Vbanco, rama alta", "499 kOhm 0.1% 25 ppm 0603 (2 en serie = 998 kOhm)", "TC0325B499KT5F", "C53109418", 2,
  "2x249 kOhm 0.1% en serie"),
 ("P7", "R_DIV4", "Divisor de Vbanco, rama baja", "18.2 kOhm 0.1% 25 ppm 0603", "RT0603BRD0718K2L", "C861175", 1,
  "RT0603BRD0718K2L"),
 ("P7", "C_DIV2", "Filtro del divisor", "1 nF 50 V X7R 0402", "0402B102K500NT", "C1523", 1,
  "0402B102K500NT"),
 ("P7", "R_VI", "Serie de entrada de U3B", "220 Ohm 0402 1%", "0402WGF2200TCE", "C25091", 1,
  "0402WGF2200TCE"),
 ("P7", "C_VI", "Filtro de entrada de U3B", "100 pF 50 V C0G 0402", "0402CG101J500NT", "C1546", 1,
  "0402CG101J500NT"),
 ("P7", "U14,U18", "Amplificador diferencial", "INA132UA, ganancia 1, SOIC-8", "INA132UA/2K5", "C38199", 2,
  "INA132U/2K5 C2057349"),
 ("P7", "U9,U15", "Comparadores de 5 V y 100 V", "TLV3012BIDBVR, comparador + referencia 1.242 V", "TLV3012BIDBVR", "C20345924", 2,
  "TLV3012AIDBVR C62505 (stock 2); TLV3011 + TL431"),
 ("P7", "U17", "Comparador de OCP de 40 ns", "TLV3201AIDBVR, comparador 40 ns SOT-23-5", "TLV3201AIDBVR", "C105188", 1,
  "TLV3201AIDCKR C130037 (SC-70-5)"),
 ("P7", "U10,U11,U12", "Compuertas AND de habilitacion", "74LVC1G08GW SOT-353", "74LVC1G08GW", "C52140431", 3,
  "74LVC1G08FW5-7 C150443"),
 ("P7", "Q3,Q4", "Interlock de descarga y testigo", "MMBT3906 PNP SOT-23", "MMBT3906", "C7420354", 2,
  "MMBT3906LT1G C53444"),
 ("P7", "D_LED", "Testigo de banco cargado", "LED rojo 0603", "KT-0603R", "C2286", 1,
  "KT-0603R"),
 ("P7", "R_TH5,R_THOCP", "Umbral 5 V y 35 A", "12.4 kOhm 0.1% 25 ppm 0603", "TNPW060312K4BEEA", "C4264927", 2,
  "12.4 kOhm 1% C855341 (sin stock)"),
 ("P7", "R_THOV", "Umbral 100 V", "8.45 kOhm 0.1% 25 ppm 0603", "RT0603BRD078K45L", "C861590", 1,
  "7.15 kOhm 1%"),
 ("P7", "R_THB", "Umbral 100 V y 35 A, rama baja", "10 kOhm 0.1% 25 ppm 0603", "RT0603BRD0710KL", "C95204", 2,
  "10 kOhm 0.1%"),
 ("P7", "R_TH1K", "Umbral 5 V, rama baja", "1 kOhm 0.1% 25 ppm 0603", "RT0603BRD071KL", "C110776", 1,
  "1 kOhm 0.1%"),
 ("P7", "R_ATT1,R_ATT2,R_ATT3,R_ATT4", "Atenuador 0,5 del canal Vbanco", "10 kOhm 0.1% 25 ppm 0603", "RT0603BRD0710KL", "C95204", 4,
  "4 x 10k 0.1%"),
 ("P7", "R_HYS", "Histeresis de comparadores", "1 MOhm 1206 1%", "CRG1206F1M0", "C4141712", 3,
  "1 MOhm 0603 C22356470 (sin stock retail)"),
 ("P7", "R_PD", "Pull-down de fallo seguro", "100 kOhm 0603 1%", "0603WAF1003T5E", "C25803", 3,
  "0603WAF1003T5E"),
 ("P7", "R_PU", "Pull-up/pull-down 10 kOhm", "10 kOhm 0402 1%", "0402WGF1002TCE", "C25744", 5,
  "0402WGF1002TCE"),
 ("P7", "R_B", "Base de PNP de interlock", "4.7 kOhm 0402 1%", "0402WGF4701TCE", "C25900", 2,
  "0402WGF4701TCE"),
 ("P7", "R_LED3", "Serie del LED testigo", "1 kOhm 0402 1%", "0402WGF1001TCE", "C11702", 1,
  "0402WGF1001TCE"),
 ("P7", "J_S,J_C", "Interconexion con S y C", "Header 2x5 2.54 mm, caja IDC", "2.54-2*5P", "C5665", 2,
  "BH254V-10P C492442"),
]


def price_at(prices, qty, fallback):
    best = None
    for p in sorted(prices or [], key=lambda x: x.get("min_qty", 1)):
        if qty >= p.get("min_qty", 1):
            best = p.get("price")
    return best if best is not None else fallback


def main():
    out = []
    total5 = 0.0
    total1 = 0.0
    for bloque, des, fun, desc, mpn, lcsc, qty, alt in ROWS:
        c = CACHE.get(lcsc, {})
        q1 = price_at(c.get("prices"), 1, c.get("price_usd"))
        q100 = price_at(c.get("prices"), 100, c.get("price_usd"))
        stock = c.get("stock")
        # precio de compra al qty real (5 placas)
        p5 = price_at(c.get("prices"), qty * 5, c.get("price_usd"))
        total5 += (p5 or 0) * qty * 5
        total1 += (q1 or 0) * qty
        out.append({
            "bloque": bloque, "designador": des, "funcion": fun,
            "descripcion": desc, "mpn": mpn, "lcsc_pn": lcsc,
            "cantidad": qty,
            "precio_q1_usd": f"{q1:.4f}" if q1 is not None else "",
            "precio_q100_usd": f"{q100:.4f}" if q100 is not None else "",
            "stock_lcsc": stock if stock is not None else "",
            "alternativa": alt,
            "en_techo": "si",
            "nota": "",
        })
    # notas de stock/MOQ
    for r in out:
        c = CACHE.get(r["lcsc_pn"], {})
        stock = c.get("stock")
        if stock is not None and isinstance(stock, (int, float)) and stock < r["cantidad"] * 5:
            r["nota"] = f"stock {stock} < {r['cantidad']*5} para 5 placas"
        if r["lcsc_pn"] == "C142957":
            r["nota"] = "stock 5 = exacto para 5 placas; segunda fuente DigiKey"
        if r["lcsc_pn"] == "C47278851":
            r["nota"] = "stock 37; no alcanza para 100 placas"
        if r["lcsc_pn"] == "C4264927":
            r["nota"] = "precio q1 alto; alternativa 1% sin stock"
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    print(f"Escrito {OUT} ({len(out)} lineas)")
    print(f"Total 1 placa (q1): {total1:.2f} USD")
    print(f"Total 5 placas (precio qty real): {total5:.2f} USD  ({total5/5:.2f} USD/placa)")
    # lineas sin stock
    for r in out:
        if "stock" in r["nota"]:
            print("  AVISO:", r["designador"], r["lcsc_pn"], r["nota"])


if __name__ == "__main__":
    main()
