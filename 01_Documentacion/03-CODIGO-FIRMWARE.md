---
title: Código y Evolución del Firmware — Trazador I-V Capacitivo
tags:
  - project/iv-tracer
  - firmware
  - code
  - changelog
  - versioning
status: completo
version: 4
date: 2026-06-29
aliases:
  - Firmware Trazador
  - Versiones Trazador
  - Changelog Trazador
---
# Código y Evolución del Firmware

> [!info] Contexto
> Este documento traza la evolución del firmware y documenta las funciones clave. La teoría detrás del código está en [[02-DESARROLLO-TEORIA-FIRMWARE]]. **No se incluyen volcados completos de código fuente** — sólo extractos ilustrativos de funciones clave. El código completo se anexa como archivos `.ino`/`.txt`.

---

## 1. Línea de tiempo de versiones

> [!note] Desarrollo en espiral
> El firmware evolucionó en seis "vueltas", cada una añadiendo capacidades sobre la anterior. La numeración v1–v6 se reconstruyó a partir del historial de chats y archivos de código.

```
v1 ──► v2     ──►       v3 ──► v4      ──►          v5 ──► v6
[STM32 básico]   [ESP32 + INA228 + OLED] [aislamiento + PCB + FSM diag/trace]
```

| Versión | Plataforma | Hitos principales |
|---|---|---|
| **v1** | STM32 | Concepto capacitivo básico (equipo anterior) |
| **v2** | STM32 | Refinamiento del prototipo capacitivo |
| **v3** | ESP32-C3 | Migración de MCU, primer driver INA228 |
| **v4** | ESP32-C3 | Integración OLED, lectura I/V estable |
| **v5** | ESP32-C3 | Aislamiento galvánico, PCB en KiCad |
| **v6** | ESP32-C3 | FSM con diagnóstico y trazado, correcciones de muestreo |

> [!tip] Versión vigente
> El firmware maestro actual es **`TrazadorIV_v2.ino`** (también referido como `CodigoDelTrazadorV2.txt`), que implementa la FSM de 12 estados descrita en [[02-DESARROLLO-TEORIA-FIRMWARE#5. Máquina de estados finita (FSM)]]. La etiqueta interna "v2" corresponde a la segunda iteración mayor del firmware ESP32, dentro del hito v6 de la línea espiral.

---

## 2. Mapa de archivos de código

> [!note] Inventario de los archivos fuente analizados

| Archivo | Rol | Estado |
|---|---|---|
| **`TrazadorIV_v2.ino`** / `CodigoDelTrazadorV2.txt` | Firmware maestro vigente (FSM 12 estados) | Referencia principal |
| `Diagnostico_Integral_OLED_INA228_SD_PWM` | Prototipo de diagnóstico integral | Limitación conocida (ver abajo) |
| `Code_Trazador_IV_final.txt` | Variante con LCD 20×4 en vez de OLED | Histórico |
| `CodeTracerV3.txt` / `CodeTrazerV3.txt` | Iteraciones v3 (migración ESP32) | Histórico |
| `Codigo_Completo.txt` | Versión integral intermedia | Histórico |
| `codigopara-mejorar.txt` | Borrador con mejoras propuestas | Trabajo en curso |

> [!warning] Limitación del prototipo de diagnóstico
> `Diagnostico_Integral_OLED_INA228_SD_PWM` usaba un PWM de 600 ms y sólo capturaba **1–2 muestras por ciclo**, insuficiente para reconstruir la curva. Esta limitación motivó la corrección de muestreo durante la carga implementada en el firmware maestro ([[02-DESARROLLO-TEORIA-FIRMWARE#2. El barrido ocurre en la CARGA, no en la descarga]]).

---
## 3. Bugs corregidos en v2

> [!success] Cinco correcciones documentadas en el CHANGELOG
> Estas son las correcciones que llevaron el firmware ESP32 a un estado funcional. El detalle de los valores correctos del INA228 vive en [[02-DESARROLLO-TEORIA-FIRMWARE#4. Configuración autoritativa del INA228]].

### Bug 1 — VBUS leído como 0,195 V en vez de ~12 V
- **Causa:** faltaba el desplazamiento `>> 4` del registro VBUS y existía una doble división por el LSB.
- **Arreglo:** aplicar `(raw >> 4) * 195.3125e-6` una sola vez.

```cpp
// Lectura correcta de VBUS (ejemplo ilustrativo)
uint32_t raw = readReg24(REG_VBUS);
float vbus_V = (float)(raw >> 4) * 195.3125e-6f;  // 195.3125 µV/bit
```

### Bug 2 — Inicialización inestable de la MicroSD
- **Causa:** arranque poco fiable del bus SPI/SD.
- **Arreglo:** pull-up en CS, `delay` previo, reintentos a 400 kHz / 4 MHz / 1 MHz, `SD.end()` entre intentos y verificación de `cardType()`.

### Bug 3 — Falso positivo en `OLED begin()`
- **Causa:** `begin()` reportaba éxito aunque el OLED no estuviera presente.
- **Arreglo:** hacer un *ping* I2C a la dirección 0x3C antes de inicializar.

### Bug 4 — SHUNT_CAL incorrecto
- **Causa:** se usaba 125 (valor dividido por 4) en lugar de **500**.
- **Arreglo:** fijar `SHUNT_CAL = 500` (0x01F4).

### Bug 5 — DIETEMP sin desplazamiento
- **Causa:** faltaba el `>> 4` en el registro de temperatura.
- **Arreglo:** `temp_C = (raw >> 4) * 7.8125e-3`.

> [!bug] Bug aún abierto
> La columna `temp_C` del CSV se escribe como **0.000** literal en vez de la lectura real. Ver [[02-DESARROLLO-TEORIA-FIRMWARE#7. Formato de datos (CSV)]].

---

## 4. Nuevas funcionalidades en v2

- Máquina de estados de 12 estados con diagnóstico de arranque y trazado.
- Muestreo correcto durante la fase **CHARGE** (corrección conceptual).
- Guardado de sesiones en MicroSD (`/IV_SESS####.csv`).
- Modo **OTA** vía AP WiFi tras 30 s sin panel.
- Protocolo de comandos **UART/JSON** (`CMD:START/STOP/OTA/STATUS/RESET`).
- Límites de seguridad y `safetyStop()`.

---

## 5. Cambios de la corrección de muestreo

> [!important] Refactor asociado a "muestrear en CARGA"
> | Antes | Ahora |
> |---|---|
> | Muestreo en `DISCHARGE` | Muestreo en `CHARGE` |
> | Variable `dischargeStartUs` | Variable `sweepStartUs` |
> | Etiqueta CSV `"DISCHARGE"` | Etiqueta CSV `"CHARGE"` |
> | — | Nueva función `takeSweepSample()` |
> | MAX_SAMPLES ≈ 287 | **MAX_SAMPLES = 450** |
> | Tiempos previos | `T_PRE_DISCHARGE 750 / T_DEADTIME1 20 / T_CHARGE 300 / T_DEADTIME2 20 / T_DISCHARGE 420` (ms) |

---
## 6. Funciones clave

> [!note] Extractos ilustrativos (no es el código completo)

### `takeSweepSample()` — captura una muestra del barrido
Lee VBUS, VSHUNT, corriente y potencia del INA228 y la almacena en el buffer de barrido durante la fase CHARGE.

```cpp
// Pseudocódigo / extracto ilustrativo
void takeSweepSample() {
  if (sampleCount >= MAX_SAMPLES) return;
  uint32_t now = micros();
  samples[sampleCount].t_us   = now - sweepStartUs;
  samples[sampleCount].vbus_V = ina228_readVBus();
  samples[sampleCount].i_A    = ina228_readCurrent();
  samples[sampleCount].p_W    = samples[sampleCount].vbus_V * samples[sampleCount].i_A;
  sampleCount++;
}
```

### `ina228_ping()` — verificación previa al barrido
Confirma que el INA228 responde por I2C antes de conmutar potencia. Si falla, no se entra en CHARGE.

```cpp
bool ina228_ping() {
    uint16_t devId = ina228_readReg16(INA228_REG_DEVICE_ID);
    return (devId != 0x0000 && devId != 0xFFFF);
}
``` 
### `safetyStop()` — parada segura
Se invoca al superar `SAFETY_MAX_VBUS` (45 V), `MAX_CURRENT` (22 A) o `MAX_TEMP` (85 °C); descarga el capacitor y pasa a `STATE_ERROR`. Ver [[02-DESARROLLO-TEORIA-FIRMWARE#6. Límites de seguridad]].

```cpp
void safetyStop(const char* reason) {
    digitalWrite(PIN_CARGA,    LOW);
    digitalWrite(PIN_DESCARGA, LOW);
    outputsEnabled = false;
    
    strncpy(errorMsg, reason, sizeof(errorMsg) - 1);
    errorMsg[sizeof(errorMsg) - 1] = '\0';
    
    Serial.print(F("{\"evt\":\"error\",\"msg\":\""));
    Serial.print(reason);
    Serial.println(F("\"}"));
    
    oled_error(reason);
    currentState = STATE_ERROR;
    stateEnteredAt = millis();
}
```

---
## 7. Entorno de compilación

| Herramienta               | Versión                   | Uso                 |
| ------------------------- | ------------------------- | ------------------- |
| Arduino IDE               | 2.x                       | Compilación y carga |
| Librería Adafruit INA228  | —                         | Driver del sensor   |
| Librería Adafruit SSD1306 | —                         | Pantalla OLED       |
| Librería `SD.h`           | —                         | MicroSD             |
| Soporte de placa          | arduino-esp32 (Espressif) | XIAO ESP32-C3       |

> [!tip] Referencias de depuración
> Issues conocidos del soporte ESP32 y del foro Seeed están centralizados en [[05-REFERENCIAS-CENTRALIZADAS#Recursos de firmware y foros]].
