# Instalación del entorno ESP32 (PlatformIO + ESP-IDF) en jcmachine

Reproducible desde cero en Omarchy/Arch, **sin sudo** y **sin escribir en `/opt`**.
Todo queda en el `$HOME`: `~/.local` (binarios), `~/.platformio`, `~/.espressif`,
`~/esp/esp-idf`. Duración real: ~10 min con buena red, ~9 GB de descarga.

Versiones resultantes: PlatformIO Core 6.2.0 · espressif32 8.0.0 · ESP-IDF v5.5.6 ·
OpenOCD v0.12.0-esp32-20260831 · GCC Xtensa 14.2.0 · CMake 3.30.2 · Ninja 1.12.1.

---

## 0. Requisitos previos

Comprobados en la máquina (ninguno necesita instalación):

```bash
git --version        # 2.56.0
gcc --version        # 16.2.1 (solo para el host_test)
uv --version         # 0.12.12  (en ~/.hermes/bin/uv)
python3.11 --version # 3.11.16  (uv-managed, en ~/.local/bin)
df -h /home          # 375 GB libres
```

> **Por qué Python 3.11 y no el 3.14 del sistema:** ESP-IDF 5.5 crea un venv
> atado a la versión de `python3` que encuentra. Con 3.14 el venv se llamaría
> `idf5.5_py3.14_env` y algunas dependencias (p. ej. `pyserial`, `future`) aún
> no están probadas. Se fija 3.11.16, que es la que usa el ecosistema ESP32.

---

## 1. PlatformIO Core (usuario, vía uv)

```bash
uv tool install --python 3.11 platformio
```

`uv` instala el paquete en un venv propio (`~/.local/share/uv/tools/platformio`)
y enlaza los ejecutables en `~/.local/bin`, que ya está en el `PATH`.
No hace falta tocar `~/.bashrc`.

```bash
pio --version        # PlatformIO Core, version 6.2.0
which pio            # /home/jc/.local/bin/pio
```

<details>
<summary>Alternativas si no hubiera uv</summary>

```bash
pipx install platformio
# o, sin pipx:
python3.11 -m venv ~/.venvs/platformio
~/.venvs/platformio/bin/pip install platformio
ln -s ~/.venvs/platformio/bin/pio ~/.local/bin/pio
```
</details>

## 2. Plataforma espressif32 + toolchains

```bash
pio pkg install --global --platform espressif32
pio pkg list --global          # debe mostrar: espressif32 @ 8.0.0
```

Esto descarga ~5 GB en `~/.platformio`: toolchain Xtensa y RISC-V, Arduino core
3.3.12 (`framework-arduinoespressif32` 4.30312.261024), esptool, GDB y
`tool-openocd-esp32`. El `pio project init` de un board ESP32-S3 los resuelve
también automáticamente.

Proyecto mínimo de prueba (requisito 2) — ya creado en `pio_s3_blink/`:

```bash
pio project init --board esp32-s3-devkitc-1
# platformio.ini resultante (versión final en ./platformio.ini):
#   [env:esp32-s3-devkitc-1]
#   platform = espressif32
#   board = esp32-s3-devkitc-1
#   framework = arduino
#   monitor_speed = 115200
#   build_flags = -DBOARD_HAS_PSRAM -DARDUINO_USB_CDC_ON_BOOT=1
pio run                        # -> SUCCESS
```

Salida real: `RAM: 7.0% (22816/327680)`, `Flash: 9.6% (320900/3342336)`,
`firmware.bin` 326 416 B.

**Trampa del C3 (V6):** con `-DARDUINO_USB_CDC_ON_BOOT=1` el core Arduino 3.x
exige también `-DARDUINO_USB_MODE=1`, o falla con
`error: 'USBSerial' was not declared in this scope`. El `platformio.ini` de
referencia ya lo incluye.

## 3. ESP-IDF v5.5.6 en `~/esp`

Clon superficial (mucho más rápido que el completo; los submódulos también):

```bash
mkdir -p ~/esp && cd ~/esp
git clone --depth 1 --branch v5.5.6 --recursive --shallow-submodules \
    https://github.com/espressif/esp-idf.git esp-idf
# 674 MB, commit 880a203a
```

Instalador oficial, forzando Python 3.11 mediante un shim en el `PATH`
(es la clave para que el venv salga como `idf5.5_py3.11_env`):

```bash
mkdir -p ~/.local/bin/py311shim
ln -sf ~/.local/share/uv/python/cpython-3.11-linux-x86_64-gnu/bin/python3.11 \
       ~/.local/bin/py311shim/python3

cd ~/esp/esp-idf
PATH="$HOME/.local/bin/py311shim:$PATH" IDF_TOOLS_PATH="$HOME/.espressif" \
    ./install.sh esp32s3
```

> `install.sh` sólo instala el toolchain del target pedido (`esp32s3`) y, con
> `IDF_TOOLS_PATH=~/.espressif`, todo queda en el `HOME`. Añadir `esp32c3` al
> final si se quiere el V6 en el mismo árbol:
> `./install.sh esp32s3 esp32c3`.

### 3.1 cmake y ninja (paso que falla si se omite)

En IDF 5.5 `cmake` y `ninja` están marcados como **optional** y `install.sh` no
los trae si no detecta una versión del sistema. En esta máquina no había
ninguno, así que se instalan aparte (sin sudo):

```bash
cd ~/esp/esp-idf
PATH="$HOME/.local/bin/py311shim:$PATH" . ./export.sh
python tools/idf_tools.py install cmake ninja
# cmake 3.30.2 -> ~/.espressif/tools/cmake/3.30.2/bin/cmake
# ninja 1.12.1 -> ~/.espressif/tools/ninja/1.12.1/ninja
```

Sin este paso `idf.py build` aborta con
`CMake was not found in PATH. Please install CMake` (o `ninja: command not found`).

### 3.2 Activar el entorno

`export.sh` detecta el `python3` del `PATH` y busca el venv correspondiente. Como
el `python3` por defecto es 3.14, **hay que anteponer el shim** o falla con:

```
ERROR: ESP-IDF Python virtual environment ".../idf5.5_py3.14_env/bin/python"
not found. Please run the install script to set it up before proceeding.
```

Para no repetirlo, este repo trae `entorno_idf.sh`:

```bash
source ./entorno_idf.sh
idf.py --version            # ESP-IDF v5.5.6
xtensa-esp32s3-elf-gcc --version   # 14.2.0
cmake --version; ninja --version   # 3.30.2 / 1.12.1
```

> **Ojo:** `source export.sh | tail` NO funciona: la tubería ejecuta el `source`
> en una subshell y los `export` se pierden. Redirigir a un fichero
> (`source export.sh > /tmp/x.log 2>&1`) o no redirigir.

### 3.3 Compilar el ejemplo oficial y el proyecto V7

```bash
# hello_world, en una copia fuera del árbol de IDF
cp -r ~/esp/esp-idf/examples/get-started/hello_world ~/tmp_hello
cd ~/tmp_hello && idf.py set-target esp32s3 && idf.py build
# -> hello_world.bin 163 KB

# esqueleto del trazador
cd <toolchain>/firmware_v7_test/idf
idf.py set-target esp32s3          # aplica sdkconfig.defaults (8 MB flash, PSRAM OPI)
idf.py build                       # -> firmware_v7_test.bin 257 984 B
```

## 4. Depuración: OpenOCD + JTAG

El ESP32-S3 tiene **USB-JTAG en el silicio** (GPIO19/20), así que se depura con
el mismo cable USB, sin ESP-Prog.

```bash
source ./entorno_idf.sh

# ¿está todo?
openocd --version                  # v0.12.0-esp32-20260831
echo $OPENOCD_SCRIPTS              # .../openocd-esp32/share/openocd/scripts
ls $OPENOCD_SCRIPTS/board/esp32s3-builtin.cfg
```

Con la placa conectada:

```bash
# terminal 1: servidor GDB
idf.py openocd                     # usa board/esp32s3-builtin.cfg, puerto 3333

# terminal 2: cliente GDB con símbolos del proyecto
idf.py gdb                         # break en app_main, `c` para continuar
```

Sin placa, la prueba de humo es:

```bash
openocd -f board/esp32s3-builtin.cfg -c "init; shutdown"
# Info : esp_usb_jtag: capabilities descriptor set to 0x2000
# Error: esp_usb_jtag: could not find or open device!      <- esperado sin placa
```

En PlatformIO el `platformio.ini` de referencia ya define `debug_tool`:

```bash
cd firmware_v7_test/platformio
pio debug                          # OpenOCD + GDB, break en setup()
```

| Necesidad | `debug_tool` | Notas |
|---|---|---|
| USB-JTAG del S3 | `esp-builtin` | sin hardware extra; `debug_speed = 20000` |
| ESP-Prog externo | `esp-prog` | TDI 41, TDO 40, TCK 39, TMS 42, GND común |
| S3 con FTDI | `esp-prog` + `-f board/esp32s3-ftdi.cfg` | solo IDF |

Si `openocd` no ve la placa: comprobar que el cable es de **datos** (no solo
carga), que se usa el puerto USB nativo (`USB`), y que el usuario tiene permisos
sobre el dispositivo (`ls -l /dev/ttyACM*`; en Omarchy el grupo `uucp`/`plugdev`
suele estar configurado por udev).

## 5. Verificación final

```bash
cd <toolchain>
./verificar_entorno.sh              # 12 OK, 0 avisos, 0 fallos -> exit 0
./verificar_entorno.sh --versiones  # solo versiones, ~2 s
./verificar_entorno.sh --sin-idf    # sin compilar con IDF
```

El script comprueba: `pio` + plataforma + framework, `idf.py`, OpenOCD (versión,
binario y `esp32s3.cfg`), GDB/GCC Xtensa, el test nativo de la FSM, y compila
`pio_s3_blink`, `firmware_v7_test/platformio` y `firmware_v7_test/idf`.

## 6. Desinstalar / limpiar (si hace falta)

```bash
uv tool uninstall platformio          # PlatformIO Core
rm -rf ~/.platformio                  # toolchains y paquetes PIO (5.7 GB)
rm -rf ~/.espressif ~/esp/esp-idf     # IDF + toolchains (4.8 GB)
rm -rf ~/.local/bin/py311shim         # shim de python
```

## 7. Resumen de rutas

| Qué | Dónde |
|---|---|
| `pio` / `platformio` | `~/.local/bin/pio` → `~/.local/share/uv/tools/platformio` |
| Toolchains PlatformIO | `~/.platformio/packages`, `~/.platformio/platforms` |
| ESP-IDF | `~/esp/esp-idf` (v5.5.6) |
| Toolchains IDF, OpenOCD, cmake, ninja | `~/.espressif/tools` |
| venv Python de IDF | `~/.espressif/python_env/idf5.5_py3.11_env` |
| Shim python3 → 3.11 | `~/.local/bin/py311shim/python3` |
| Activador | `<toolchain>/entorno_idf.sh` |
