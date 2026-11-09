#!/bin/bash
# Verificacion estable del validador docx sobre los 6 anexos diligenciados
cd "/c/Users/JC/Documents/Proyecto_JPCC/Diligenciados" || exit 1
for f in ANEXO-*.docx; do
  r1=$(python "C:/Users/JC/AppData/Local/hermes/skills/productivity/docx/scripts/docx_validate.py" "$f" 2>/dev/null | grep -o '"ok": [a-z]*' | head -1)
  r2=$(python "C:/Users/JC/AppData/Local/hermes/skills/productivity/docx/scripts/docx_validate.py" "C:/Users/JC/Documents/Proyecto_JPCC/Diligenciados/$f" 2>/dev/null | grep -o '"ok": [a-z]*' | head -1)
  echo "$f | rel: $r1 | abs: $r2"
done
