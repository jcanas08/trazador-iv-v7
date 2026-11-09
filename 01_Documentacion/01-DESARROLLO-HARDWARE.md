---
title: Desarrollo de Hardware — Trazador I-V Capacitivo
tags:
  - project/iv-tracer
  - hardware
  - electronics
  - pcb
  - power-electronics
status: completo
version: 4
date: 2026-06-29
aliases:
  - Hardware Trazador
  - Esquemático IV Tracer
  - BOM Trazador
  - Curve_Tracer_IV
---
# Desarrollo de Hardware

> [!info] Contexto
> Este documento describe el diseño electrónico del trazador. Para la visión general ver [[00-PROYECTO-PRINCIPAL]]; para la teoría de funcionamiento y firmware ver [[02-DESARROLLO-TEORIA-FIRMWARE]].

---

## 1. Diseño principal: dos dominios de tierra

El sistema separa físicamente dos dominios eléctricos para proteger la electrónica de control de las altas tensiones y corrientes del panel:

- **Dominio de potencia — `GND_Panels`:** panel solar, capacitor, Relés, MOSFETs, resistencia de descarga, shunt. Maneja hasta decenas de voltios y amperios.
- **Dominio de control — `GND_Low`:** XIAO ESP32-C3, OLED, MicroSD, lógica a 3,3 V. Maneja las potencias bajas y las señales de control.

> [!warning] Aislamiento galvánico obligatorio
> Los dos dominios **no comparten tierra directa**. La comunicación entre ellos pasa por **optoacopladores PC817** (señales de control) y **Aislamiento I2C**. Esto evita que un transitorio de la etapa de potencia destruya el microcontrolador.

---

## 2. Diagrama de bloques eléctrico

![[Curve_Tracer_VI-schematic-2.pdf]]

---
## 3. Etapa de potencia

### 3.1 Carga capacitiva

| Componente              | Valor / Modelo                                 | Función                                                           |
| ----------------------- | ---------------------------------------------- | ----------------------------------------------------------------- |
| Capacitor electrolítico | **6800 µF / 100 V**                            | Carga electrónica que recorre la curva I-V. Almacena ≈ 3 J a 30 V |
| Resistencia de descarga | **R100W10RJ — 10 Ω / 100 W**                   | Disipa la energía del capacitor de forma segura tras el barrido   |
| MOSFETs                 | **IRF630N** (IRF630NSTRLPBF, N-channel, 200 V) | Conmutan los caminos de carga y descarga                          |
| Shunt de medición       | **1 mΩ**                                       | Convierte corriente en una caída de tensión medible por el INA228 |

> [!note] Por qué 6800 µF / 100 V
> El valor de capacitancia define cuánto dura el barrido y cuántas muestras caben en la curva. 100 V de aislamiento da margen frente al Voc del panel y picos transitorios. El detalle de constantes de tiempo está en [[02-DESARROLLO-TEORIA-FIRMWARE#3. Constantes de tiempo y energía]].

### 3.2 Excitación de gate de los MOSFETs

Los MOSFET de potencia se controlan desde el lado de baja tensión a través de optoacopladores. La tensión de gate (12 V) se genera **localmente en el dominio de potencia**:

> 📌 **Circuito Original:** Circuito usado como referencia para la conmutación de la parte de potencia (R + C + Zener + PC817 + Mosfets). ![[006.jpg]]

- Toma de los ~12 V del panel a través de una resistencia serie de **≈ 5,2 kΩ**.
- Regulada por un **diodo Zener de 12 V** que fija la tensión de gate.
- El **PC817** acopla ópticamente la señal del ESP32-C3 (3,3 V) hacia este circuito de gate, manteniendo la separación de tierras.

> [!warning] Verificar disipación de la resistencia serie de gate
> Con ~12 V y 5,2 kΩ la corriente es baja, pero conviene confirmar la potencia disipada y la corriente de excitación del optoacoplador en el peor caso.
### 3.3 Conmutación e interrupción

- **Relé de potencia G3F-12MV3** (bobina 12 V) para conmutar la conexión del panel/cargas con aislamiento físico. La señal de mando llega aislada desde el ESP32-C3 a los mosfets y estos conmutan los relés para la carga o descarga del circuito.

> 📌 **Esquemático Potencia:** Esquemático KiCad de la parte de potencia (R serie + Zener + PC817 + Relés + Mosfets). ![[005.jpg]]

---

## 4. Sensor de medición — INA228

El **INA228** es el corazón metrológico del instrumento: un monitor de potencia digital de **ADC de 20 bits** que mide simultáneamente voltaje de bus, voltaje de shunt, corriente, potencia, energía, carga y temperatura. Vea los detalles del chip en: [[ina228.pdf]]

| Característica | Valor |
|---|---|
| Resolución ADC | 20 bits |
| Voltaje de bus máximo | ± 85 V |
| Interfaz | I2C (dirección **0x40**) |
| Pin de alerta | INT → GPIO20 |

> [!tip] La configuración completa de registros, LSBs y calibración del INA228 vive en un único lugar autoritativo: [[02-DESARROLLO-TEORIA-FIRMWARE#4. Configuración autoritativa del INA228]]. No la dupliques en otros documentos; enlázala.

---

## 5. Periféricos del dominio de control

![[Curve_Tracer_VI-schematic-6.pdf]]

| Periférico         | Modelo / Especificación          | Bus          | Notas                         |
| ------------------ | -------------------------------- | ------------ | ----------------------------- |
| Pantalla           | **OLED SSD1306** 128×64          | I2C **0x3C** | Muestra parámetros en campo   |
| Medidor de batería | **BQ27421YZFR-G1A** (fuel gauge) | I2C          | Estado de carga               |
| Almacenamiento     | **MicroSD** 16 GB, FAT32         | SPI          | Guarda los CSV de cada ensayo |
![[Curve_Tracer_VI-schematic-5.pdf]]

| Periférico         | Modelo / Especificación                  | Bus      | Notas                         |
| ------------------ | ---------------------------------------- | -------- | ----------------------------- |
| Microcontrolador   | **XIAO ESP32-C3** (RISC-V 160 MHz, WiFi) | I2C, SPI | Cerebro del sistema           |
| Batería            | **LiPo 3,7 V / 600 mAh**                 | N/A      | Operación portátil            |
| Protección batería | **XB5353A**                              | N/A      | Protección de carga/descarga  |

### 5.1 Cadena de alimentación y aislamiento (componentes nuevos)

A partir del inventario de datasheets/3D del proyecto se incorporan los siguientes componentes de alimentación, regulación y aislamiento, que complementan la arquitectura de dos dominios de tierra (§1):

![[Curve_Tracer_VI-schematic-4.pdf]]

| Componente | Modelo | Función |
|---|---|---|
| Regulador lineal | **L7812CV** | Genera +12 V regulados (p. ej. excitación de gate / lógica de potencia) |
| Regulador conmutado (buck) | **LM5164DDAR** | Reduce de forma eficiente la tensión de entrada a un riel intermedio |
| Convertidor DC-DC aislado | **B0303S-1W** | Aísla y entrega 3,3 V a un dominio separado (1 W) |
| Aislador I2C | **ISO1540DR** | Aísla galvánicamente el bus I2C entre dominios |
| Relé de potencia | **G3F-12MV3** | Conmutación de potencia con aislamiento físico (bobina 12 V) |
| Ventilador de refrigeración | **SF5015SM12** | Disipación activa de la etapa de potencia/resistencia de descarga |
| Resistencia de potencia | **R100W10RJ** | Resistencia 10 Ω / 100 W (descarga del capacitor — ver §3.1) |
| Disipador | **XSD** | Disipador térmico de MOSFETs/resistencia |

> [!note] Coherencia con el diseño previo
> El **G3F-12MV3** concreta el "relé de potencia" genérico de §3.3, y la **R100W10RJ** concreta la "resistencia de descarga 10 Ω / 100 W" de §3.1. El **ISO1540** materializa el aislamiento del bus I2C que antes solo se describía conceptualmente; revisar si convive con los PC817 o los reemplaza en el camino I2C.


---

## 6. Mapa de pines (XIAO ESP32-C3)

> [!info] Tabla autoritativa de pinout
> Esta es la asignación de pines de referencia. Cualquier documento que mencione un pin debe enlazar aquí: `[[01-DESARROLLO-HARDWARE#6. Mapa de pines (XIAO ESP32-C3)]]`.

En caso de duda vea también toda la información disponible de la [[esp32-c3_datasheet.pdf]]

| GPIO       | Señal                    | Función                        |
| ---------- | ------------------------ | ------------------------------ |
| GPIO2      | Enable (strapping, HIGH) | Habilitación general           |
| GPIO3      | PIN_CARGA                | Control MOSFET de carga        |
| GPIO5      | PIN_DESCARGA             | Control MOSFET de descarga     |
| GPIO6      | SDA                      | I2C datos (INA228, OLED)       |
| GPIO7      | SCL                      | I2C reloj                      |
| GPIO8      | SCK                      | SPI reloj (MicroSD)            |
| GPIO9      | MISO                     | SPI entrada                    |
| GPIO10     | MOSI                     | SPI salida                     |
| GPIO4 (D2) | SD_CS                    | Chip-select MicroSD            |
| GPIO20     | INA_INT                  | Interrupción/alerta del INA228 |

> [!warning] GPIO2 es pin de strapping
> GPIO2 influye en el arranque del ESP32-C3 y debe estar en **HIGH** en el momento del boot. Cuidar que el circuito externo no lo fuerce a un nivel incorrecto durante el reset.

---

## 7. Diseño de PCB (KiCad)

El proyecto KiCad se llama **`Curve_Tracer_IV`** (autor: Juan Esteban C.) y consta de **3 hojas** de esquemático, con una jerarquía aproximada:

```
Root (Curve_Tracer_IV)
 ├── CONTROL_MAIN   (XIAO, lógica 3,3V, alimentación, batería)
 ├── POWER_MAIN     (capacitor, MOSFETs, shunt, R descarga, relé, aisladores)
 └── PERIFERICOS_MAIN    (OLED, MicroSD, fuel gauge, reguladores)
```

Consulte aquí todo lo que corresponde al diseño: [[Curve_Tracer_VI-schematic.pdf]]

### 7.1 Layout de PCB y renders 3D — espacios para enlazar

> [!info] Vistos en la exposición (diapositiva 14)
> La exposición muestra el **layout de PCB** (capas roja/verde/azul) y **renders 3D** de la placa (vista superior e inferior).

|       Recurso        | Enlace                                |
| :------------------: | ------------------------------------- |
|     Layout PCB 1     | [[Curve_Tracer_VI-fabrication-6.pdf]] |
|     Layout PCB 2     | [[Curve_Tracer_VI-fabrication-7.pdf]] |
|     Layout PCB 3     | [[Curve_Tracer_VI-fabrication-8.pdf]] |
|     Layout PCB 4     | [[Curve_Tracer_VI-fabrication-9.pdf]] |
| Render 3D (superior) | ![[Curve_Tracer_VI-top.png]]          |
| Render 3D (inferior) | ![[Curve_Tracer_VI-bottom.png]]       |

---

## 8. Simulaciones (LTspice) — espacios para enlazar

> [!info] Simulaciones
> El proyecto incluye **dos simulaciones LTspice** del circuito de relé/conmutación, con sus formas de onda, siendo una para el circuito con parámetros ideales y el segundo para valores más realistas.

![[Pasted image 20260630154522.png]]

Enlace de herramienta en [[05-REFERENCIAS-CENTRALIZADAS#7. Herramientas de desarrollo]].

---

## 9. Consideraciones térmicas

> [!danger] Energía y disipación
> El capacitor de 6800 µF cargado a ~30 V almacena ≈ 3 J. Toda esa energía se disipa en la **resistencia de descarga de 10 Ω / 100 W** en cada ciclo. Aunque la energía por ciclo es baja, ensayos repetidos a alta tasa pueden calentar la resistencia.

- Usar resistencia tipo **RX24 / RXG** con disipador metálico/chasis.
- Vigilar la temperatura del MOSFET de descarga (conduce el pico de corriente de descarga).
- El INA228 reporta su propia temperatura de die (DIETEMP); el firmware aplica un límite de seguridad de **85 °C** ([[02-DESARROLLO-TEORIA-FIRMWARE#6. Límites de seguridad]]).
- Disipación activa mediante el ventilador **SF5015SM12** y disipador **XSD** sobre los elementos críticos (§5.1).

---

## 10. Lista de materiales (BOM) — resumen

> [!note] BOM consolidada de los componentes principales. Los códigos LCSC y datasheets están en [[05-REFERENCIAS-CENTRALIZADAS]].

| #   | Componente              | Valor / Modelo                     | Cant. | Dominio      |
| --- | ----------------------- | ---------------------------------- | ----- | ------------ |
| 1   | Microcontrolador        | XIAO ESP32-C3                      | 1     | Control      |
| 2   | Sensor de potencia      | INA228                             | 1     | Medición     |
| 3   | Shunt                   | 1 mΩ                               | 1     | Potencia     |
| 4   | Capacitor electrolítico | 6800 µF / 100 V                    | 1     | Potencia     |
| 5   | Resistencia de descarga | R100W10RJ (10 Ω / 100 W)           | 1     | Potencia     |
| 6   | MOSFET N-channel        | IRF630NSTRLPBF (IRF630N, 200 V)    | 2     | Potencia     |
| 7   | Optoacoplador           | PC817X2CSP9F (PC817)               | ≥2    | Aislamiento  |
| 8   | Relé de potencia        | G3F-12MV3 (bobina 12 V)            | ≥1    | Potencia     |
| 9   | Diodo Zener gate        | 12 V                               | —     | Potencia     |
| 10  | Resistencia serie gate  | ≈ 5,2 kΩ                           | —     | Potencia     |
| 11  | Pantalla OLED           | HS96L03W2C03 (SSD1306 128×64, I2C) | 1     | Control      |
| 12  | MicroSD (slot)          | SD-Card, 16 GB FAT32               | 1     | Control      |
| 13  | Batería                 | LiPo 3,7 V / 600 mAh               | 1     | Alimentación |
| 14  | Protección batería      | XB5353A                            | 1     | Alimentación |
| 15  | Fuel gauge              | BQ27421YZFR-G1A                    | 1     | Alimentación |
| 16  | Regulador lineal        | L7812CV (+12 V)                    | 1     | Alimentación |
| 17  | Regulador buck          | LM5164DDAR                         | 1     | Alimentación |
| 18  | DC-DC aislado           | B0303S-1W (3,3 V, 1 W)             | ≥1    | Alimentación |
| 19  | Aislador I2C            | ISO1540DR                          | 1     | Aislamiento  |
| 20  | Ventilador              | SF5015SM12                         | 1     | Térmica      |
| 21  | Disipador               | XSD                                | ≥1    | Térmica      |

> [!note] Nomenclatura
> Los nombres en mayúsculas (p. ej. `IRF630NSTRLPBF`, `HS96L03W2C03`) son las **referencias exactas de fabricante** tal como aparecen en las carpetas de datasheets/3D del proyecto. Sus datasheets y modelos 3D se centralizan en [[05-REFERENCIAS-CENTRALIZADAS]].