# Decisión de sensor y conmutación — V7-A

> **Nota (2026-11-09): documento histórico de la primera propuesta.** La decisión vigente es
> **AMC3301DWER** (corriente) + **AMC1311BDWVR** (tensión) + **B0303S** + **ADS131M04**; el
> AMC3301 no va en el canal de tensión por su `IIB` de −30 µA y su entrada de 22 kΩ. Ver
> `NOTA_MEDIDA_AMC3301_ADS131M04.md` y D-003 en `00_Gestion/DECISIONES.md`.

**Fecha:** 2026-11-09 · **Base:** `06_Investigacion/2026-11_Actualizacion_SoA/sensado/INFORME.md`
(stock y precio consultados el 2026-11-09 en LCSC/JLCPCB y DigiKey).
**Estado:** recomendación técnica cerrada; falta la confirmación del alcance (72 V vs 100 V).

## 1. Veredicto

**Cadena recomendada a 100 V: 2× AMC3301DWER + ADS131M04IPWR, shunt 2 mΩ en el lado HV.**

| Métrica | Valor |
|---|---|
| Costo del bloque de medida | 13,22 USD qty1 · ~10,2 USD qty100 |
| Error por canal | ≤0,32 % RSS sin calibrar · ≤0,2 % tras calibración de 1 punto |
| Velocidad | 200 puntos en 6,25 ms a 32 kSPS (3,1 ms a 64 kSPS) |
| Aislamiento | 4,25 kVrms (UL1577) / 6 kVpk, DC/DC integrado |
| Muestreo | 4 canales **simultáneos** |

**Cadena recomendada a 72 V: INA228 + shunt 1 mΩ, sin divisor.** Es un *cost-down* legítimo
(8,71 USD) **solo si** se acepta tierra común, envolvente cerrada y que el operador no toque
USB/debug con el panel conectado. A 72 V el banco almacena 17,9 J y la resistencia de descarga de
26 J alcanza.

## 2. Por qué la simultaneidad decide

Durante la carga, `dV/dt = I/C`. Con 2200 µF y 30 A son 13,6 mV/µs. Si V e I se convierten en
secuencia (INA228/239: 50 µs entre ambas), el par (V,I) queda desfasado y **P se sobreestima
2,3 % con 50 µs y 4,5 % con 100 µs a 30 V**. Eso es del mismo orden que el presupuesto de 3 % en
Pmax. Se puede corregir en firmware con `V(t+Δt) = V(t) + I·Δt/C`, pero C es un electrolítico
±20 %, así que queda ~0,5 % residual. El ADS131M04 muestrea los 4 canales a la vez: el desfase
desaparece.

## 3. Fallos del BOM actual que esta verificación destapó

| Parte | Problema | Sustituto |
|---|---|---|
| HF105F (C2976768) | Máx. 28 VDC / 20 A; **no conmuta 100 VDC**. Además es la variante de bobina **5 V**, no 12 V | IRFP4568PBF (150 V, 171 A, 5,9 mΩ, C2920, 2,30 USD) + TLP5702 (C163201, 0,62 USD) + B1212S-1WR3 (C3031174, 1,25 USD) = **4,47 USD** |
| HF49FD (C28975) | A 100 VDC solo corta 0,3 A | Solo como relé de señal, no para el banco |
| VS-25TTS16 | **Stock 0** en las 6 variantes LCSC | TYN1225RG-JSM (C7498983, 25 A/1200 V, 0,38 USD) para pulso; no sirve para corte bidireccional |
| HFD4/5-S1R (C124871) | **Stock 0** | Buscar alternativa o eliminar del banco |
| B0505S-1WR3 | Aísla **1500 VDC**, no 3 kVDC | Mantener solo si la barrera es funcional; para reforzada usar B1212S |
| RD 10 Ω/100 W | Dimensionada para 26 J; a 100 V son **34,5 J** | Verificar energía o subir a 150 W / 2× en paralelo |

## 4. Consecuencia sobre el alcance

| Alcance | Sensor | Banco | Energía | Costo bloque medida | Veredicto |
|---|---|---|---|---|---|
| **72 V / 30 A** | INA228 directo (VBUS 85 V) | 2200/4700 µF | 17,9 J | 8,71 USD | Cost-down viable con tierra común |
| **100 V / 30 A** | AMC3301 + ADS131M04 | 2200/4700 µF | 34,5 J | 13,22 USD | Única opción que cumple aislamiento y simultaneidad |

La diferencia de costo entre ambos alcances es de **4,51 USD** en el bloque de medida, más el
aislamiento y la envolvente. Si el techo de 100 USD se respeta, el alcance de 100 V sigue siendo
posible: el sobrecosto no es el que rompe el presupuesto (el banco y la mecánica pesan más).

## 5. Riesgos

- **Stock del ADC:** ADS131M04IPWR 743 uds en LCSC y 0 en DigiKey (1 840 en tránsito al
  10-11-2026). Segunda fuente: ADS131M08IPBSR (C2862610, 9 283 uds, 4,37 USD, 32 kSPS).
- **Todos los IC son Extended** en JLCPCB: ~3 USD por referencia y lote (~9 USD por corrida de
  5 placas).
- **Atenuador 2:1** tras el AMC (salida ±2,05 V vs fondo de escala ±1,2 V del ADS131M04): usar
  0,1 %/25 ppm; aporta 0,05–0,1 %.
- **Divisor 400:1** a 100 V: 3× 1 MΩ 1206 en serie, 0,1 %, con ranura y guard-ring.
- **Tensión real:** un panel de 100 V Voc a 25 °C sube ~10 % a −10 °C. Declarar el rango de
  entrada como **110 V** y revisar el divisor y el MOSFET (150 V da margen; el AMC3301 admite
  1,2 kVrms de trabajo).
