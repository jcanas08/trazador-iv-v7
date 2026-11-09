# firmware_v7_test — esqueleto FSM del Trazador I-V V7

Prueba de que el toolchain instalado sirve para el proyecto real, no solo de
que los compiladores existen. El **mismo núcleo portable** se compila con dos
toolchains distintos para el mismo chip.

```
firmware_v7_test/
├── common/fsm_core.c, fsm_core.h   ← FSM portable, sin HAL (fuente única)
├── platformio/                     ← envoltura Arduino:  pio run
├── idf/                            ← envoltura ESP-IDF:  idf.py build
└── host_test/                      ← test unitario en el PC: gcc + ./host_test
```

## Qué hace la FSM

`INIT → IDLE → SWEEP → REPORT → IDLE` (cíclico, no bloqueante):

1. **INIT**: `Wire.begin()` / `i2c_new_master_bus()` en SDA=5, SCL=6 y
   `SPI.begin()` / `spi_bus_initialize()` en SCK=7, MISO=8, MOSI=9, CS=44.
2. **IDLE**: espera; cada 100 ticks lanza un barrido.
3. **SWEEP**: 12 puntos de 0 a 3300 mV (paso 300 mV). Por cada punto fija la
   tensión, espera el asentamiento y lee el sensor.
4. **REPORT**: calcula Voc, Isc y Pmax y vuelca la curva en CSV por Serial.

El sensor es **simulado** (curva analítica de célula FV:
`I(V) = Isc·(1 − e^((V−Voc)/a))`, Isc = 480 mA, Voc = 3.3 V, a = 0.45 V).
Sustituir `hal_sensor_read()` por la lectura real del INA/ADC es el único
cambio necesario para pasar a hardware.

## Compilar y ejecutar

```bash
# 1) PlatformIO (Arduino)
cd platformio && pio run

# 2) ESP-IDF
cd ../idf
source ../../../entorno_idf.sh        # o: source ~/esp/esp-idf/export.sh con el shim
idf.py set-target esp32s3             # solo la primera vez
idf.py build

# 3) Test nativo en el PC (no necesita placa)
cd ../host_test
gcc -std=c11 -Wall -Wextra -I../common ../common/fsm_core.c host_test.c -o host_test -lm
./host_test        # -> [TEST] RESULTADO: PASS (6 checks)
```

Resultados obtenidos (2026-11-09):

| Build | Resultado | Tamaño |
|---|---|---|
| `pio run` (S3, Arduino) | SUCCESS | 376 816 B, Flash 11.1 %, RAM 7.4 % |
| `idf.py build` (S3) | SUCCESS | 257 984 B, 75 % libre en partición app |
| `host_test` | PASS (6 checks) | Isc 479 686 µA, Pmax 996 093 µW @ 2400 mV |

## Pines

Valores por defecto para **Seeed XIAO ESP32-S3 (Sense)**; se cambian por
`-DPIN_*` en `platformio.ini` o editando los `#define` en `idf/main/main.c`.
LED en GPIO21 (XIAO); en un devkitc-1 el LED es GPIO2.

## Nota sobre PSRAM

`-DBOARD_HAS_PSRAM` solo tiene efecto si el módulo lleva PSRAM (la variante
Sense, 8 MB OPI). En un S3 sin PSRAM el firmware arranca igual pero
`ESP.getPsramSize()` devuelve 0. En el C3 no existe: no definir el flag.
