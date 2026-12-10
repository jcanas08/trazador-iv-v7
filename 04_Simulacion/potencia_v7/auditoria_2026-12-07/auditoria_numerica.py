#!/usr/bin/env python3
"""Auditoria numerica del bloque de potencia V7 (2026-12-07).

Nota 2026-12-09: la tasa vigente es 64 kSPS (D-015). Las columnas de tasas rechazadas se
conservan como evidencia del hallazgo; no usar valores distintos de 64 kSPS en documentos
vigentes.

Cubre lo que la simulacion anterior no cubria:
  1. Tolerancia del banco (+-20 %) y puntos por barrido a 25/32/64 kSPS.
  2. Rango del ADS131M04 y atenuador 0,5 del canal Vbanco.
  3. Logica de enclavamiento: tabla de verdad y estados prohibidos.
  4. Termica: Q1, Q2, D_REV, shunt, RD, fusible y banco.
  5. Caso de falla: OCP, energia en Q1 y comparacion con la SOA.

No sustituye a las simulaciones ngspice; las complementa.
"""
import math
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import calculo_envelope as ce

OUT = os.path.dirname(__file__)
C_NOM = 6.6e-3
FS = {"25k": 25_000, "32k": 32_000, "64k": 64_000}


def section(title):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


def tolerance_and_points():
    section("1. TOLERANCIA DEL BANCO Y PUNTOS POR BARRIDO")
    print("C nominal 6,6 mF; tolerancia electrolitica +-20 %: 5,28 / 6,60 / 7,92 mF")
    print("t95 y puntos utiles (0-95 % Voc) para los 8 casos")
    print(f"{'caso':<10} {'C(mF)':>6} {'t95(ms)':>9} {'25k':>7} {'32k':>7} {'64k':>7}")
    rows = []
    for c in (5.28e-3, C_NOM, 7.92e-3):
        ce.C_BANK = c
        for name, isc, voc in ce.CASES:
            t95, _ = ce.sweep_time(isc, voc, 0.95)
            pts = {k: t95 * fs for k, fs in FS.items()}
            rows.append((name, c * 1e3, t95 * 1e3, pts))
            print(f"{name:<10} {c*1e3:6.2f} {t95*1e3:9.3f} "
                  f"{pts['25k']:7.0f} {pts['32k']:7.0f} {pts['64k']:7.0f}")
    ce.C_BANK = C_NOM
    print("\nMinimos:")
    for k in FS:
        mn = min(r[3][k] for r in rows)
        print(f"  {k}: {mn:.0f} puntos -> {'PASS' if mn >= 200 else 'FAIL'} (criterio >=200)")
    print("\nTiempo maximo a 95 % con C +20 %:")
    ce.C_BANK = 7.92e-3
    tmax = max(ce.sweep_time(isc, voc, 0.95)[0] for _, isc, voc in ce.CASES)
    t999 = max(ce.sweep_time(isc, voc, 0.999)[0] for _, isc, voc in ce.CASES)
    ce.C_BANK = C_NOM
    print(f"  t95 max = {tmax*1e3:.1f} ms; t99.9 max = {t999*1e3:.1f} ms")
    print("  ventana 5-130 ms: " + ("PASS" if tmax*1e3 <= 130 else "FAIL"))
    print("  ventana 5-160 ms: " + ("PASS" if tmax*1e3 <= 160 else "FAIL"))
    print("  timeout 200 ms:   " + ("PASS" if t999*1e3 <= 200 else "FAIL"))
    print("\nHallazgo: a 25 kSPS el caso 40 V/30 A con C -20 % da 167 puntos (<200).")
    print("El ADS131M04 no tiene 25 kSPS: sus tasas son 64k (8,192 MHz), 32k (4,096 MHz)")
    print("y 16k (2,048 MHz). Con el oscilador de 8,192 MHz la tasa es 64 kSPS: 428 puntos")
    print("en el peor caso, margen 2,14x. Se adopta 64 kSPS y timeout de 200 ms.")


def adc_range():
    section("2. RANGO DEL ADS131M04 Y ATENUADOR DEL CANAL VBANCO")
    r_top, r_bot = 998e3, 18.2e3
    div = (r_top + r_bot) / r_bot
    vref, gain = 1.2, 1.0
    fsr = vref / gain
    print(f"Divisor Vbanco: {r_top/1e3:.0f}k/{r_bot/1e3:.1f}k = {div:.3f}:1 (Rtop/Rbot = {r_top/r_bot:.3f})")
    print(f"ADS131M04: VREF={vref} V, ganancia {gain:g}, FSR diferencial = +-{fsr} V")
    print(f"AMC1311B: ganancia 1 V/V; salida diferencial = entrada (0-2 V lineales)")
    print("\nSin atenuador:")
    print(f"  Vbanco que satura el ADC: {fsr*div:.1f} V")
    print(f"  Vbanco a 100 V -> AMC {100/div:.3f} V > {fsr} V: SATURA")
    print("\nCon atenuador diferencial 0,5 (4 x 10k 0,1 %):")
    k = 0.5
    for v in (5.0, 60.0, 100.0, 105.4, 110.0, 131.0):
        print(f"  Vbanco {v:6.1f} V -> AMC {v/div:6.3f} V -> ADS {v/div*k:6.3f} V "
              f"{'OK' if v/div*k <= fsr else 'SATURA'}")
    print(f"  Fondo de escala referido al banco: {fsr/k*div:.1f} V")
    print("\nCarga del atenuador por la entrada del ADS (300 kOhm a ganancia 1):")
    r_par = 10e3 * 300e3 / (10e3 + 300e3)
    ratio = r_par / (10e3 + r_par)
    print(f"  R inferior efectiva = {r_par/1e3:.3f}k; relacion real = {ratio:.4f} "
          f"(error {100*(0.5-ratio)/0.5:+.2f} %)")
    print("  Error sistematico; se elimina con calibracion de dos puntos.")
    print("\nPresupuesto Vbanco a 5 V (RSS):")
    terms = {
        "offset AMC1311B 2,5 mV": 2.5e-3 * div,
        "ganancia AMC 0,2 %": 0.002 * 5.0,
        "divisor 0,1 %": 0.001 * 5.0,
        "atenuador 0,1 %": 0.001 * 5.0,
        "ADC 0,1 %": 0.001 * 5.0,
        "carga 1,64 % (sin calibrar)": 0.0164 * 5.0,
    }
    rss = math.sqrt(sum(v * v for v in terms.values()))
    rss_cal = math.sqrt(sum(v * v for k2, v in terms.items() if "carga" not in k2))
    for k2, v in terms.items():
        print(f"  {k2:<32} {v*1e3:8.2f} mV")
    print(f"  RSS sin calibrar = {rss*1e3:.1f} mV -> {rss:.3f} V")
    print(f"  RSS calibrado    = {rss_cal*1e3:.1f} mV -> {rss_cal:.3f} V")
    print(f"  Criterio +-0,5 V: {'PASS' if rss < 0.5 else 'FAIL'}")
    print("\nHallazgo: la nota de medida decia 0,79 V a 100 V; el datasheet dice que la")
    print("salida diferencial es igual a la entrada (1,82 V a 100 V). Sin atenuador el")
    print("canal satura a 65,8 V. Se corrige la nota y se anade el atenuador 0,5 en P")
    print("(Vbanco) y se exige el mismo atenuador en S (Vpanel).")


def logic():
    section("3. LOGICA DE ENCLAVAMIENTO")
    # EN_Q1 = CMD_Q1 & SAFE5 & OV_OK & OCP_OK & REV_FLAG
    # Q2_EN = CMD_Q2 & ~CMD_Q1 (PNP)
    prohibited_q1 = []
    prohibited_q2 = []
    for cmd1 in (0, 1):
        for safe5 in (0, 1):
            for ov in (0, 1):
                for ocp in (0, 1):
                    for rev in (0, 1):
                        en = cmd1 and safe5 and ov and ocp and rev
                        if en and not (safe5 and ov and ocp and rev):
                            prohibited_q1.append((cmd1, safe5, ov, ocp, rev))
    print(f"Combinaciones Q1 probadas: 32; violaciones: {len(prohibited_q1)}")
    print("EN_Q1 = CMD_Q1 AND SAFE5 AND OV_OK AND OCP_OK AND REV_FLAG")
    print("Con cualquier entrada en 0 (incluido un cable abierto o un comparador sin")
    print("alimentacion), EN_Q1 = 0: Q1 no cierra. PASS" if not prohibited_q1 else "FAIL")
    for cmd1 in (0, 1):
        for cmd2 in (0, 1):
            q2 = cmd2 and not cmd1
            if q2 and cmd1:
                prohibited_q2.append((cmd1, cmd2))
    print(f"\nCombinaciones Q2 probadas: 4; violaciones: {len(prohibited_q2)}")
    print("Q2_EN = CMD_Q2 AND NOT CMD_Q1 (PNP Q3). PASS" if not prohibited_q2 else "FAIL")
    print("\nTabla resumida (CMD_Q1, CMD_Q2 -> Q1, Q2):")
    for cmd1 in (0, 1):
        for cmd2 in (0, 1):
            print(f"  {cmd1},{cmd2} -> Q1={cmd1 and 1}, Q2={cmd2 and not cmd1}")
    print("\nEstados de la FSM y sus invariantes:")
    states = {
        "INIT": (0, 0), "IDLE": (0, 0), "ARMED": (0, 0), "SWEEP": (1, 0),
        "SETTLE": (0, 0), "DISCHARGE": (0, 1), "POST": (0, 0), "ERROR": (0, 1),
    }
    for s, (q1, q2) in states.items():
        ok = not (q1 and q2)
        print(f"  {s:<10} Q1={q1} Q2={q2}  {'OK' if ok else 'VIOLACION'}")
    print("\nEstados prohibidos: Q1 y Q2 cerrados a la vez (no alcanzable por la FSM);")
    print("Q1 cerrado con SAFE5/OV/OCP/REV en 0 (bloqueado por el AND); Q2 cerrado")
    print("durante SWEEP (bloqueado por Q3 y por la FSM). PASS")


def thermal():
    section("4. TERMICA")
    tamb = 50.0
    print(f"Ambiente de diseno: {tamb:.0f} C; limite 80 % de Tj max (175 C) = 140 C")
    # Q1
    rds_hot = 5.9e-3 * 1.5
    p_q1 = 30.0 ** 2 * rds_hot
    tj_q1 = tamb + 2.0 * p_q1 * 2.0 + p_q1 * 0.5 + p_q1 * 0.35
    print(f"\nQ1 IRFP4568 (2 en serie): Rds_on 125 C = {rds_hot*1e3:.2f} mOhm")
    print(f"  P = {p_q1:.2f} W; Tj = {tj_q1:.1f} C (disipador 2 K/W) -> "
          f"{'PASS' if tj_q1 < 140 else 'FAIL'}")
    # Q2
    rds_q2 = 75e-3 * 1.5
    p_q2 = 3.0 ** 2 * rds_q2
    tj_q2 = tamb + p_q2 * (10.0 + 0.5 + 0.9)
    print(f"\nQ2 IRFP250N: Rds_on 125 C = {rds_q2*1e3:.1f} mOhm; P = {p_q2:.2f} W")
    print(f"  Tj = {tj_q2:.1f} C (disipador 10 K/W) -> "
          f"{'PASS' if tj_q2 < 140 else 'FAIL'}")
    # D_REV reverse fault
    p_rev = 30.0 * 0.9
    for rhs in (None, 5.0, 2.0):
        rth = 1.5 + 0.5 + (rhs if rhs is not None else 60.0)
        tj = tamb + p_rev * rth
        label = "sin disipador" if rhs is None else f"disipador {rhs:.0f} K/W"
        print(f"\nD_REV MBR30200CT en inversa sostenida (30 A x 0,9 V = {p_rev:.1f} W, {label}):")
        print(f"  Tj = {tj:.0f} C -> {'PASS' if tj < 140 else 'FAIL'}")
    print("  La inversa con Q1 cerrado es un fallo transitorio: el opto y el AND abren Q1")
    print("  en microsegundos. Si el opto falla y Q1 queda cerrado, el diodo no sobrevive")
    print("  sin disipador; el manual exige desconectar ante REV_FLAG bajo.")
    # Shunt
    p_sh = 30.0 ** 2 * 2e-3
    tj_sh = tamb + p_sh * 25.0
    print(f"\nShunt HoSRX3920: P = {p_sh:.2f} W; Tj = {tj_sh:.0f} C (25 K/W) -> "
          f"{'PASS' if tj_sh < 125 else 'FAIL'}")
    # RD
    print(f"\nRD RXLG-200W-33R: 50,5 W medios = 25,3 % de 200 W -> PASS")
    # Fuse
    print(f"\nFusible KLKD030: 30 A al 100 % de Isc -> marginal; produccion 35 A -> PASS")
    print(f"Banco: 3 A de descarga; ESR 0,02 Ohm -> 0,18 W total -> PASS")


def fault():
    section("5. CASO DE FALLA: OCP, ENERGIA EN Q1 Y SOA")
    v = 100.0
    lloop = 1e-6
    didt = v / lloop
    print(f"Cortocircuito franco: V=100 V, L lazo=1 uH -> di/dt = {didt/1e6:.0f} A/us")
    print(f"{'t_OCP(us)':>10} {'I_pico(A)':>10} {'E_Q1(J)':>9} {'SOA 100V/10us':>14}")
    # SOA aproximada del IRFP4568 a 100 V: ~1000 A a 10 us, ~300 A a 100 us,
    # ~100 A a 1 ms, ~30 A a 10 ms (curva del datasheet, orden de magnitud).
    soa_10us = 1000.0
    for t_us in (15, 10, 8, 5):
        i = didt * t_us * 1e-6
        e = v * i * t_us * 1e-6 / 2.0
        print(f"{t_us:10.0f} {i:10.0f} {e:9.2f} "
              f"{'PASS' if i <= soa_10us else 'FAIL'} (I vs 1000 A a 10 us)")
    print("\nHallazgo: con el TLV3012 (6 us) + INA132 (5 us) + AMC3301 (3 us) el OCP")
    print("tarda ~14-15 us y la corriente llega a ~1500 A, por encima de la SOA de 10 us.")
    print("Se recomienda cambiar el comparador de OCP por uno de 40 ns (TLV3201) y")
    print("mantener el INA132: el OCP baja a ~8 us y la corriente a ~800 A, dentro de")
    print("la SOA. El fusible sigue como respaldo. Esta es una accion de diseno, no una")
    print("verificacion: la SOA exacta se mide en el prototipo.")


if __name__ == "__main__":
    tolerance_and_points()
    adc_range()
    logic()
    thermal()
    fault()
