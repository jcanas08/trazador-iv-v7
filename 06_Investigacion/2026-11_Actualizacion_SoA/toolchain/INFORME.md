# Entorno de firmware ESP32-S3 para el Trazador I-V V7

**Fecha:** 2026-11-09 · **Máquina:** jcmachine (Omarchy/Arch, kernel 7.2.15, x86_64)
**Alcance:** compilar, flashear y depurar sin GUI de Arduino, sin sudo y sin escribir en `/opt`.

## Veredicto

**ENTORNO LISTO Y VERIFICADO.** Los dos toolchains compilan el esqueleto del
trazador para ESP32-S3 de principio a fin: PlatformIO (Arduino) y ESP-IDF 5.5.6.
El binario del V7 se genera en ambos sistemas y la misma FSM corre nativa
en el PC (PASS).

La comprobación automática `./verificar_entorno.sh` devuelve **12 OK, 0 avisos,
0 fallos, exit 0**.

## Versiones exactas instaladas

| Componente | Versión | Ruta |
|---|---|---|
| PlatformIO Core | 6.2.0 | `~/.local/bin/pio` (uv tool, Python 3.11.16) |
| Plataforma espressif32 | 8.0.0 | `~/.platformio` |
| Arduino core ESP32 | 4.30312.261024 (core 3.3.12) | `~/.platformio/packages` |
| toolchain-xtensa-esp-elf (PIO) | 14.2.0+20260121 | idem |
| ESP-IDF | v5.5.6 (commit 880a203a) | `~/esp/esp-idf` (674 MB) |
| GCC Xtensa (IDF) | 14.2.0 · crosstool-NG esp-14.2.0_20260121 | `~/.espressif/tools` |
| OpenOCD | v0.12.0-esp32-20260831 | `~/.espressif/tools/openocd-esp32` |
| GDB | esp-gdb 17.1_20260402 | idem |
| CMake / Ninja | 3.30.2 / 1.12.1 | `~/.espressif/tools` |
| venv Python de IDF | 3.11.16 (`idf5.5_py3.11_env`) | `~/.espressif/python_env` |

Ocupación: `~/.platformio` 5.7 GB, `~/.espressif` 4.1 GB, `~/esp/esp-idf` 674 MB.

## Qué se compiló (evidencia real)

| Prueba | Comando | Resultado |
|---|---|---|
| Blink + Serial + PSRAM, S3 | `pio run -e esp32-s3-devkitc-1` en `pio_s3_blink/` | **SUCCESS**, 326 416 B, Flash 9.6 %, RAM 7.0 % |
| Blink, C3 (V6) | `pio run -e esp32-c3` | **SUCCESS**, 12 s |
| FSM V7, S3, Arduino | `pio run` en `firmware_v7_test/platformio/` | **SUCCESS**, 376 816 B, Flash 11.1 %, RAM 7.4 % |
| FSM V7, S3, ESP-IDF | `idf.py set-target esp32s3 && idf.py build` | **SUCCESS**, 257 984 B |
| `hello_world` oficial | `idf.py build` (copia en scratch) | **SUCCESS**, 163 k B |
| FSM nativa en el PC | `gcc … && ./host_test` | **PASS (6 checks)** |

La FSM reporta valores coherentes con el modelo:
`Voc=3300 mV`, `Isc=479 686 µA`, `Pmax=996 093 µW @ 2400 mV`
(FF ≈ 0.63, correcto). El test unitario destapó un bug antes de llegar al
hardware: `int16_t` no representa 480 mA en µA; el campo pasó a `int32_t`.

El build de ESP-IDF aplicó `sdkconfig.defaults` (flash 8 MB, PSRAM OPI 8 MB,
consola USB-Serial-JTAG); los argumentos de flasheo generados muestran
`--flash_size 8MB`, lo que confirma que el fichero se leyó.

## Depuración en esta máquina (OpenOCD + JTAG)

El ESP32-S3 lleva **USB-JTAG integrado**: no hace falta ESP-Prog, basta el
cable USB de datos al puerto nativo. Verificado aquí:

* `openocd --version` → `v0.12.0-esp32-20260831` (binario existe y ejecuta).
* Arranque real: `openocd -f board/esp32s3-builtin.cfg -c "init; shutdown"`
  → carga `esp_usb_jtag` y termina con `could not find or open device!`
  **porque no hay placa conectada**: es el resultado correcto sin hardware.
* Scripts presentes: `target/esp32s3.cfg`, `board/esp32s3-builtin.cfg`,
  `interface/esp_usb_jtag.cfg`, `board/esp32s3-ftdi.cfg`,
  `interface/ftdi/esp_ftdi.cfg`.
* `idf.py openocd --help` y `idf.py gdb --help` responden.

**Con ESP-IDF** (dos terminales, ambas con `source entorno_idf.sh`):

```bash
# terminal 1 — servidor JTAG
idf.py openocd
# terminal 2 — GDB con el ELF del proyecto
idf.py gdb
```

`idf.py openocd` usa por defecto `board/esp32s3-builtin.cfg`. Con un ESP-Prog
externo: `idf.py openocd --openocd-commands "-f board/esp32s3-ftdi.cfg"` o
`OPENOCD_COMMANDS`. Para otra velocidad: `-c "adapter speed 20000"`.

**Con PlatformIO** (`platformio.ini` ya trae `debug_tool`):

```bash
cd firmware_v7_test/platformio
pio debug                          # arranca OpenOCD + GDB, rompe en setup()
pio debug --interface=gdb -x "monitor reset halt"
```

`debug_tool = esp-builtin` usa el USB-JTAG del chip; `debug_tool = esp-prog`
selecciona el programador externo. El paquete `tool-openocd-esp32`
(2.1200.20230419) ya está descargado, así que `pio debug` no requiere red.

**Cableado ESP-Prog → S3** (si se usa externo): TDI→GPIO41, TDO→GPIO40,
TCK→GPIO39, TMS→GPIO42, GND común, y **no** conectar 3V3 si la placa ya está
alimentada por USB.

## Dónde está cada cosa

```
toolchain/
├── INFORME.md, INSTALACION.md, platformio.ini   ← este informe y referencia
├── verificar_entorno.sh        ← 12 comprobaciones + builds, exit 0/1
├── entorno_idf.sh              ← source para activar IDF (con shim py3.11)
├── pio_s3_blink/               ← proyecto mínimo (req. 2), S3 y C3
└── firmware_v7_test/
    ├── common/                 ← FSM portable (fuente única)
    ├── platformio/             ← envoltura Arduino
    ├── idf/                    ← envoltura ESP-IDF
    └── host_test/              ← test nativo en el PC
```

## Limitaciones y notas

1. **No hay placa conectada**, así que no se verificó `upload`/`flash` ni una
   sesión GDB contra silicio. Todo lo verificable sin hardware (compilación,
   enlazado, arranque de OpenOCD, scripts JTAG) sí está comprobado.
2. **Python**: `python3` del sistema es 3.14 y el venv de IDF se creó con
   3.11.16. Por eso existe `~/.local/bin/py311shim/python3` → 3.11 y se usa
   `source entorno_idf.sh` en vez de `source export.sh` (INSTALACION.md §3).
3. **cmake y ninja** son "optional" en IDF 5.5 y `install.sh` no los trajo; se
   instalaron con `tools/idf_tools.py install cmake ninja` (usuario, sin sudo).
4. **PSRAM**: `-DBOARD_HAS_PSRAM` y `board_build.psram_type = opi` asumen la
   variante XIAO ESP32-S3 **Sense** (8 MB). En un S3 sin PSRAM hay que quitarlos
   o el arranque falla al inicializar PSRAM. En el C3 no existe PSRAM.
5. **Pines** por defecto = XIAO S3 (I2C 5/6, SPI 7/8/9/44, LED 21); en un
   devkitc-1 el LED es GPIO2.
6. El proyecto IDF deja `build/` y `sdkconfig` como artefactos (en `.gitignore`).

## Reproducir la verificación

```bash
cd 06_Investigacion/2026-11_Actualizacion_SoA/toolchain
./verificar_entorno.sh            # ~2 min con caché; 12 OK -> exit 0
./verificar_entorno.sh --versiones # solo versiones, ~2 s
```
