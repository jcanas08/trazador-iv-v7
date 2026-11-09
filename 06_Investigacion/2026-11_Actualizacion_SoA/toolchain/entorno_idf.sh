#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# entorno_idf.sh — activa ESP-IDF v5.5.6 en la shell actual.
#
#   source entorno_idf.sh      (¡con "source"! ejecutarlo no sirve)
#   idf.py --version
#
# Por qué hace falta: ESP-IDF se instaló con Python 3.11 porque `python3` del
# sistema es 3.14 y el venv de IDF (idf5.5_py3.11_env) no coincide. export.sh
# detecta el python3 del PATH, así que anteponemos un shim con python3 -> 3.11.
# ---------------------------------------------------------------------------
export IDF_TOOLS_PATH="${IDF_TOOLS_PATH:-$HOME/.espressif}"
export IDF_PATH="${IDF_PATH:-$HOME/esp/esp-idf}"

if [ -d "$HOME/.local/bin/py311shim" ]; then
    case ":$PATH:" in
        *":$HOME/.local/bin/py311shim:"*) ;;
        *) export PATH="$HOME/.local/bin/py311shim:$PATH" ;;
    esac
fi

# shellcheck disable=SC1091
. "$IDF_PATH/export.sh"
