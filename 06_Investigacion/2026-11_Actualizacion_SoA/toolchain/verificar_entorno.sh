#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# verificar_entorno.sh — comprueba que el entorno ESP32 de jcmachine sirve
# para el Trazador I-V V7 (ESP32-S3), sin sudo y sin GUI de Arduino.
#
#   ./verificar_entorno.sh              # todo (versiones + builds + host test)
#   ./verificar_entorno.sh --versiones  # solo versiones (rápido, ~2 s)
#   ./verificar_entorno.sh --sin-idf    # omite la compilación con ESP-IDF
#
# Salida: una línea OK/FALLO por comprobación y resumen final con código de
# salida 0 (todo bien) o 1 (algo falló).
# ---------------------------------------------------------------------------
set -uo pipefail

AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PIO="${PIO:-$HOME/.local/bin/pio}"
IDF_DIR="${IDF_DIR:-$HOME/esp/esp-idf}"
export IDF_TOOLS_PATH="${IDF_TOOLS_PATH:-$HOME/.espressif}"

# ESP-IDF se instaló con Python 3.11 (ver INSTALACION.md §3). El shim hace que
# export.sh encuentre el venv idf5.5_py3.11_env aunque `python3` del PATH sea 3.14.
if [ -d "$HOME/.local/bin/py311shim" ]; then
    export PATH="$HOME/.local/bin/py311shim:$PATH"
fi
SOLOG_VERS=0
SIN_IDF=0
for a in "$@"; do
    case "$a" in
        --versiones) SOLOG_VERS=1 ;;
        --sin-idf)   SIN_IDF=1 ;;
        -h|--help)   sed -n '2,14p' "$0"; exit 0 ;;
        *) echo "argumento desconocido: $a"; exit 2 ;;
    esac
done

OK=0; FALLOS=0; AVISOS=0
ok()    { printf '  \033[32mOK\033[0m    %s\n' "$*"; OK=$((OK+1)); }
fallo() { printf '  \033[31mFALLO\033[0m %s\n' "$*"; FALLOS=$((FALLOS+1)); }
aviso() { printf '  \033[33mAVISO\033[0m %s\n' "$*"; AVISOS=$((AVISOS+1)); }
cab()   { printf '\n\033[1m== %s ==\033[0m\n' "$*"; }

# ---------------------------------------------------------------- 1. PlatformIO
cab "1. PlatformIO Core"
if [ -x "$PIO" ] || command -v pio >/dev/null 2>&1; then
    PIO_BIN="$(command -v pio || echo "$PIO")"
    V="$("$PIO_BIN" --version 2>/dev/null | head -1)"
    [ -n "$V" ] && ok "$V ($PIO_BIN)" || fallo "pio no responde a --version"
else
    fallo "pio no encontrado en $PIO ni en PATH"
    PIO_BIN=""
fi

if [ -n "$PIO_BIN" ]; then
    PLAT="$("$PIO_BIN" pkg list --global 2>/dev/null | sed -n '/^Platforms/,/^$/p' | tr '\n' ' ' | tr -s ' ')"
    if echo "$PLAT" | grep -qi espressif32; then
        ok "plataforma global: $(echo "$PLAT" | sed 's/^Platforms //; s/└── //; s/^ *//')"
    else
        fallo "plataforma espressif32 no instalada (pio pkg install --global --platform espressif32)"
    fi
    FW="$(ls -d "$HOME/.platformio/packages/framework-arduinoespressif32" 2>/dev/null)"
    [ -n "$FW" ] && ok "framework Arduino: $(basename "$FW")" || aviso "framework Arduino no cacheado aún"
fi

# ------------------------------------------------------------------- 2. ESP-IDF
cab "2. ESP-IDF"
if [ -f "$IDF_DIR/export.sh" ]; then
    # shellcheck disable=SC1091
    if ( source "$IDF_DIR/export.sh" >/dev/null 2>&1 && command -v idf.py >/dev/null 2>&1 ); then
        V="$( ( source "$IDF_DIR/export.sh" >/dev/null 2>&1; idf.py --version 2>/dev/null | tail -1 ) )"
        ok "idf.py --version: ${V:-desconocida} (IDF_PATH=$IDF_DIR)"
        IDF_LISTO=1
    else
        fallo "export.sh existe pero no define idf.py (¿falta ./install.sh esp32s3?)"
        IDF_LISTO=0
    fi
else
    fallo "no existe $IDF_DIR/export.sh (clona ESP-IDF v5.x en ~/esp/esp-idf)"
    IDF_LISTO=0
fi

# ------------------------------------------------------------------- 3. OpenOCD
cab "3. OpenOCD (depuración JTAG)"
OCD="$(find "$IDF_TOOLS_PATH/tools/openocd-esp32" -maxdepth 3 -type f -name 'openocd' 2>/dev/null | head -1)"
if [ -z "$OCD" ] && command -v openocd >/dev/null 2>&1; then
    OCD="$(command -v openocd)"
fi
if [ -n "$OCD" ]; then
    V="$("$OCD" --version 2>&1 | head -2 | tr '\n' ' ')"
    ok "$V"
    ok "binario: $OCD"
    [ -d "$IDF_TOOLS_PATH/tools/openocd-esp32" ] && \
        ls "$IDF_TOOLS_PATH/tools/openocd-esp32"/*/share/openocd/scripts/target/esp32s3.cfg >/dev/null 2>&1 && \
        ok "target script esp32s3.cfg presente"
else
    fallo "openocd no encontrado (viene con ./install.sh esp32s3)"
fi

# ------------------------------------------------------------------ 4. GDB xtensa
cab "4. GDB / toolchain Xtensa"
GDB="$(find "$IDF_TOOLS_PATH/tools/xtensa-esp-elf-gdb" -maxdepth 4 -type f -name 'xtensa-esp32s3-elf-gdb' 2>/dev/null | head -1)"
[ -n "$GDB" ] && ok "$("$GDB" --version | head -1)" || aviso "gdb xtensa-esp32s3 no encontrado"
XT="$(find "$IDF_TOOLS_PATH/tools/xtensa-esp-elf" -maxdepth 4 -type f -name 'xtensa-esp32s3-elf-gcc' 2>/dev/null | head -1)"
[ -n "$XT" ] && ok "$("$XT" --version | head -1)" || aviso "gcc xtensa-esp32s3 no encontrado"

if [ "$SOLOG_VERS" = 1 ]; then
    printf '\n\033[1mResumen:\033[0m %d OK, %d avisos, %d fallos\n' "$OK" "$AVISOS" "$FALLOS"
    exit $([ "$FALLOS" -eq 0 ] && echo 0 || echo 1)
fi

# --------------------------------------------------- 5. Test nativo (host, sin HW)
cab "5. Test unitario nativo de la FSM (host, sin hardware)"
HT="$AQUI/firmware_v7_test/host_test"
if command -v gcc >/dev/null 2>&1; then
    if ( cd "$HT" && gcc -std=c11 -Wall -Wextra -I../common ../common/fsm_core.c host_test.c \
            -o host_test -lm 2>/tmp/ht_build.err && ./host_test > /tmp/ht_run.log 2>&1 ); then
        ok "host_test: $(grep 'RESULTADO' /tmp/ht_run.log | tail -1)"
    else
        fallo "host_test falló (ver /tmp/ht_build.err y /tmp/ht_run.log)"
    fi
else
    aviso "gcc no disponible; se omite el test nativo"
fi

# ------------------------------------------------------- 6. Build PlatformIO (S3)
cab "6. Compilación PlatformIO — ESP32-S3"
if [ -n "$PIO_BIN" ]; then
    for PROY in pio_s3_blink firmware_v7_test/platformio; do
        LOG="/tmp/pio_$(echo "$PROY" | tr '/' '_').log"
        if ( cd "$AQUI/$PROY" && "$PIO_BIN" run -e esp32-s3-devkitc-1 >"$LOG" 2>&1 ); then
            BIN="$AQUI/$PROY/.pio/build/esp32-s3-devkitc-1/firmware.bin"
            SZ=$(stat -c %s "$BIN" 2>/dev/null || echo 0)
            ok "$PROY: SUCCESS, firmware.bin ${SZ} bytes ($(grep -o 'Flash:.*' "$LOG" | tail -1))"
        else
            fallo "$PROY: falló (ver $LOG)"
        fi
    done
else
    fallo "sin pio; no se compila"
fi

# ----------------------------------------------------------- 7. Build ESP-IDF (S3)
if [ "$SIN_IDF" = 1 ]; then
    cab "7. Compilación ESP-IDF — omitida (--sin-idf)"
elif [ "$IDF_LISTO" = 1 ]; then
    cab "7. Compilación ESP-IDF — ESP32-S3 (firmware_v7_test/idf)"
    IDP="$AQUI/firmware_v7_test/idf"
    LOG="/tmp/idf_fsm_build.log"
    if ( cd "$IDP" && source "$IDF_DIR/export.sh" >/dev/null 2>&1 && \
         { [ -f sdkconfig ] || idf.py set-target esp32s3 >/dev/null 2>&1; } && \
         idf.py build >"$LOG" 2>&1 ); then
        BIN="$IDP/build/firmware_v7_test.bin"
        [ -f "$BIN" ] || BIN="$(ls "$IDP"/build/*.bin 2>/dev/null | head -1)"
        SZ=$(stat -c %s "$BIN" 2>/dev/null || echo 0)
        ok "idf.py build: SUCCESS, ${BIN##*/} ${SZ} bytes"
    else
        fallo "idf.py build falló (ver $LOG; últimas líneas:)"
        tail -5 "$LOG" | sed 's/^/        /'
    fi
else
    cab "7. Compilación ESP-IDF — omitida (IDF no disponible)"
fi

# -------------------------------------------------------------------- Resumen
printf '\n\033[1m=== RESUMEN ===\033[0m\n'
printf '  Comprobaciones OK : %d\n' "$OK"
printf '  Avisos           : %d\n' "$AVISOS"
printf '  Fallos           : %d\n' "$FALLOS"
if [ "$FALLOS" -eq 0 ]; then
    printf '\n  \033[32mENTORNO LISTO\033[0m para compilar el Trazador I-V V7 (ESP32-S3).\n'
    exit 0
else
    printf '\n  \033[31mENTORNO INCOMPLETO\033[0m — revisar los FALLO anteriores.\n'
    exit 1
fi
