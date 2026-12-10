#!/bin/sh
# Instala el hook pre-commit de LTspice sin pisar un hook existente.
set -eu

root=$(git rev-parse --show-toplevel)
src="$root/04_Simulacion/ltspice/tools/git-hooks/pre-commit"
dst="$root/.git/hooks/pre-commit"

if [ -f "$dst" ]; then
    backup="$dst.bak-$(date +%Y%m%d_%H%M%S)"
    cp "$dst" "$backup"
    echo "hook existente respaldado en $backup"
fi

cp "$src" "$dst"
chmod +x "$dst"
echo "instalado: $dst"
