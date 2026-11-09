# Firmware V7

Vacío hasta que exista hardware V7. El firmware V6 está en `../` y **no es la referencia de
calibración** (ver D-007): usa `millis()` como timestamp y su `SHUNT_CAL` no coincide con el
shunt del BOM.

Requisitos para el V7 (REQ-FW-01…04):
- FSM con diagnóstico de arranque, barrido, descarga segura y `safetyStop()`.
- Timestamp con `micros()` o timer de hardware (el barrido dura 6–70 ms).
- A bordo solo Isc/Voc/MPP/FF por interpolación; nada de modelo de un diodo ni IEC 60891.
- Comandos UART/JSON y OTA.
- Tests de la FSM en host (PlatformIO `native`) antes de flashear.
