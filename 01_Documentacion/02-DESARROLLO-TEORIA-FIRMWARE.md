---
title: "Teoría de Operación y Firmware — Trazador I-V Capacitivo"
tags:
  - project/iv-tracer
  - theory
  - firmware
  - fsm
  - ina228
status: en-desarrollo
version: 2.0
date: 2026-06-29
aliases:
  - "Teoría Trazador"
  - "FSM Trazador"
  - "Configuración INA228"
  - "Máquina de estados IV"
---

# Teoría de Operación y Firmware

> [!info] Contexto
> Aquí se explica *por qué* funciona el instrumento y *cómo* lo orquesta el firmware. El hardware está en [[01-DESARROLLO-HARDWARE]]; el detalle de versiones y funciones de código en [[03-CODIGO-FIRMWARE]].

---

## 1. Principio físico: el capacitor como carga electrónica

Cuando un **capacitor descargado** se conecta a un panel solar, comienza a cargarse. La relación fundamental del capacitor es:
$$
i_C(t) = C \frac{dv_C(t)}{dt} 
$$
A medida que el voltaje del capacitor \(**Vc**\) sube desde **0 V hasta el voltaje de circuito abierto (Voc)** del panel, el par instantáneo (voltaje, corriente) **recorre toda la curva característica I-V del panel**:

- Al inicio (capacitor a 0 V) el panel está prácticamente en **cortocircuito** → corriente ≈ **Isc**.
- Al final (capacitor a Voc) la corriente cae a **cero** → punto **Voc**.
- En el camino se atraviesa el **punto de máxima potencia (MPP, Maximum Power Point)**.

> [!success] Idea central
> Un solo ciclo de carga del capacitor "barre" la curva I-V completa sin necesidad de cargas resistivas variables ni electrónica compleja de carga activa.

---

## 2. El barrido ocurre en la CARGA, no en la descarga

> [!warning] Corrección conceptual fundamental (supersede versiones tempranas)
> En firmwares iniciales el muestreo se hacía durante la **DESCARGA** del capacitor. Esto es físicamente incorrecto para trazar la curva del panel: durante la descarga el capacitor entrega energía a la resistencia de descarga, **no al panel**. La curva I-V del panel sólo se recorre cuando el panel **carga** el capacitor de 0 V a Voc.
>
> **Regla vigente:** muestrear durante la fase **CHARGE**. La descarga sólo sirve para vaciar el capacitor de forma segura antes del siguiente ciclo (sin muestrear).

Consecuencias de esta corrección en el firmware:

- La etiqueta de fase en el CSV cambió de `"DISCHARGE"` a `"CHARGE"`.
- La variable `dischargeStartUs` se renombró a `sweepStartUs`.
- Se añadió la función auxiliar `takeSweepSample()`   (ver [[03-CODIGO-FIRMWARE#Funciones clave]]).

---

## 3. Constantes de tiempo y energía

> [!note] Modelo simplificado
> La carga sigue una dinámica con constante de tiempo $$( \tau = R \cdot C )$$
>  El barrido útil es rápido; la descarga es más lenta y controlada.

| Magnitud | Valor estimado | Comentario |
|---|---|---|
| τ de carga | ≈ **0,68 ms** con 0,1 Ω · **3,4 ms** con 0,5 Ω | La R serie real del lazo (cable + relé + ESR) decide; medirla en banco |
| τ de descarga | ≈ **68 ms** | 10 Ω × 6800 µF |
| Duración descarga (5τ) | ≈ **340 ms** | Vaciado casi completo |
| Muestras por barrido | ≈ **287** (modo previo) → **300** a 1 ms/muestra (450 solo a 667 µs) | `MAX_SAMPLES=450` no cabe en 300 ms a 1 ms/muestra |
| Tasa de muestreo efectiva | 1 ms/muestra = **1 kSPS** (modo actual); el INA228 admite hasta ~11,9 kSPS (84 µs) | El timestamp con `millis()` limita a 1 ms; el V7 necesita `micros()` o timer |
| Pmax del ensayo | ≈ **145 W** | Reporte del 2026-07-01; al inicio del barrido (V=0) la potencia es 0 W |

### Tiempos de fase vigentes (firmware actual)

| Fase | Tiempo | Muestreo |
|---|---|---|
| `T_PRE_DISCHARGE` | 750 ms | No (asegura capacitor vacío) |
| `T_DEADTIME1` | 20 ms | Muestrea **Voc** |
| `T_CHARGE` | 300 ms | **Sí — barrido I-V** |
| `T_DEADTIME2` | 20 ms | No |
| `T_DISCHARGE` | 420 ms | No (vaciado seguro) |

![[RESUN_PF150P.pdf]]

> [!tip] Datos del panel de referencia (150 W) usados en validación
> Voc 22.68V · Isc 8.82A · Vmpp 18.54V · Impp 8.09A. Objetivo de error < 3 % y MPP ± 0,3 %. Ver [[00-PROYECTO-PRINCIPAL#3. Objetivos del proyecto]].

---

## 4. Configuración autoritativa del INA228

> [!important] Fuente única de verdad
> **Esta es la única sección autoritativa de configuración del INA228 en toda la bóveda.** Cualquier otro documento (hardware, código) debe enlazar aquí en lugar de duplicar estos valores: `[[02-DESARROLLO-TEORIA-FIRMWARE#4. Configuración autoritativa del INA228]]`.

### 4.1 Identificación del dispositivo

| Registro | Valor esperado | Significado |
|---|---|---|
| MANUFACTURER_ID | **0x5449** | "TI" (Texas Instruments) |
| DEVICE_ID | **0x228 / 0x0228** | Identificación del INA228 |

> [!tip] Verificar IDs al arrancar
> Leer estos registros en el diagnóstico de arranque confirma que el bus I2C y el sensor responden correctamente antes de iniciar cualquier ensayo.

### 4.2 LSB (resolución por bit)

| Magnitud | LSB | Nota |
|---|---|---|
| VBUS | **195,3125 µV/bit** | Requiere desplazamiento `>> 4` del registro crudo |
| VSHUNT | **312,5 nV/bit** | Con ADCRANGE = 0 |
| DIETEMP | **7,8125 m°C/bit** | Requiere desplazamiento `>> 4` |
| CURRENT_LSB | **38,147 µA** | = 20 / 2^19 = 20 / 524288 |

### 4.3 Calibración

| Parámetro | Valor | Nota |
|---|---|---|
| SHUNT_CAL | **500** (0x01F4) | Calculado para shunt de 1 mΩ y current_lsb de 38,147 µA |
| ADCRANGE | **0** | Rango ± 163,84 mV en el canal de shunt |

> [!danger] Errores históricos corregidos en la configuración del INA228
> 1. **VBUS leído como 0,195 V en vez de ~12 V** → faltaba el desplazamiento `>> 4` y había una doble división.
> 2. **SHUNT_CAL incorrecto** → se usaba 125 (dividido por 4) cuando el valor correcto es **500**.
> 3. **DIETEMP** → faltaba el desplazamiento `>> 4`.
>
> Detalle completo de los arreglos en [[03-CODIGO-FIRMWARE#Bugs corregidos en v2]].

>[!note] Información de configuración
>Toda la información de las tablas y la configuración principal para el **INA228** se encuentra en su respectivo datasheet: [[ina228.pdf]]

---
## 5. Máquina de estados finita (FSM)

El firmware orquesta el ensayo mediante una **máquina de estados de 12 estados**. Esto garantiza que cada acción de potencia ocurra en el orden y tiempo correctos, con verificaciones de seguridad entre fases.

```
BOOT
  │
  ▼
DIAGNOSTICS ──(fallo)──► ERROR
  │ (OK)
  ▼
IDLE ◄───────────-────┐
  │ (panel detectado) │
  ▼                   │
WAIT_PANEL            │
  │                   │
  ▼                   │
PRE_DISCHARGE   (sin panel 30s → OTA)
  │                   │
  ▼                   │
CHARGE  ◄── muestreo I-V (takeSweepSample)
  │                   │
  ▼                   │
DEADTIME1 (mide Voc)  │
  │                   │
  ▼                   │
DISCHARGE (vaciado)   │
  │                   │
  ▼                   │
DEADTIME2             │
  │                   │
  ▼                   │
PROCESS ──────────────┘  (calcula Voc/Isc/MPP/FF, guarda CSV)
  |
  + OTA   (actualización por WiFi)
  + ERROR (parada segura)
```

> [!note] Orden lógico de fases de un ensayo
> `PRE_DISCHARGE → DEADTIME1 (Voc) → CHARGE (barrido) → DEADTIME2 → DISCHARGE (vaciado)`. Los "deadtime" evitan solapamiento de conmutaciones (cross-conduction) entre los MOSFET de carga y descarga.

| Estado | Propósito |
|---|---|
| BOOT | Inicialización de periféricos |
| DIAGNOSTICS | Verifica INA228, OLED, MicroSD; lee IDs |
| IDLE | Espera, bajo consumo |
| WAIT_PANEL | Detecta presencia de panel |
| PRE_DISCHARGE | Asegura capacitor descargado antes de medir |
| CHARGE | **Barrido I-V — muestreo activo** |
| DEADTIME1 / DEADTIME2 | Tiempos muertos de seguridad |
| DISCHARGE | Vaciado seguro del capacitor (sin muestreo) |
| PROCESS | Cálculo de parámetros y guardado |
| OTA | Actualización de firmware por aire |
| ERROR | Parada segura ante condición peligrosa |

---

## 6. Límites de seguridad

> [!danger] Condiciones que disparan `safetyStop()` → STATE_ERROR
> | Límite | Valor |
> |---|---|
> | `SAFETY_MAX_VBUS` | 80 V |
> | `MAX_CURRENT` | 10 A |
> | `MAX_TEMP` | 70 °C |
>
> Además, un **watchdog de 8 s** reinicia el sistema si el firmware se cuelga.

> [!warning] Verificación previa a la carga
> Antes de entrar en `CHARGE`, el firmware ejecuta `ina228_ping()` para confirmar que el sensor responde. Si no responde, no se inicia el barrido (evita conmutar potencia "a ciegas").

---

## 7. Formato de datos (CSV)

Cada ensayo se guarda en MicroSD como `/IV_SESS0000.csv` (numeración incremental por sesión). Estructura de columnas:

```
cycle,phase,sample,timestamp_us,vbus_V,ishunt_A,power_W,vshunt_uV,temp_C
```

| Campo | Descripción |
|---|---|
| cycle | Número de ciclo de ensayo |
| phase | Fase de la FSM (ahora `CHARGE` para el barrido útil) |
| sample | Índice de muestra dentro del barrido |
| timestamp_us | Marca de tiempo en microsegundos |
| vbus_V | Voltaje de bus (panel/capacitor) |
| ishunt_A | Corriente por el shunt |
| power_W | Potencia instantánea |
| vshunt_uV | Voltaje de shunt en µV |
| temp_C | Temperatura de die del INA228 |

> [!bug] `temp_C` se escribe como 0.000
> El firmware actual escribe `temp_C` con valor literal **0.000** en lugar de la lectura real de DIETEMP. Pendiente de corregir: conectar la lectura de temperatura del INA228 ([[02-DESARROLLO-TEORIA-FIRMWARE#4.2 LSB (resolución por bit)]]) a esta columna.

---
## 8. Protocolos de comunicación

### 8.1 UART / JSON (con la PC)

El firmware acepta comandos por puerto serie para integrarse con el programa de análisis ([[04-SOFTWARE-ANALYZER]]):

| Comando | Acción |
|---|---|
| `CMD:START` | Inicia un ensayo |
| `CMD:STOP` | Detiene el ensayo |
| `CMD:OTA` | Activa modo actualización |
| `CMD:STATUS` | Reporta estado/diagnóstico |
| `CMD:RESET` | Reinicia el sistema |
Las respuestas/telemetría se envían en formato **JSON** (timestamp, voltaje, corriente, etc.).

### 8.2 OTA (actualización por WiFi)

- El ESP32-C3 levanta un punto de acceso **`TrazadorIV_OTA`** con contraseña **`trazador2026`**.
- Se activa automáticamente tras **30 s sin detectar panel** (estado IDLE/WAIT_PANEL).

### 8.3 Telemetría MQTT (visión futura)

> [!example] Origen conceptual
> El proyecto nació de la idea de un sistema **tipo MQTT** que publicara la curva I-V por WiFi a un broker. La implementación vigente prioriza almacenamiento local (MicroSD) + UART; la publicación MQTT a un broker queda como evolución.
> 📌 **Pendiente:** Definir el esquema de tópicos y el formato de payload JSON para telemetría MQTT (ver discusión en los chats de concepción) si se decide implementarla.
