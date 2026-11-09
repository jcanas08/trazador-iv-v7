# Modelos externos: qué se intentó y qué se descartó

Regla: un modelo externo entra solo si **compila y simula** en el motor que usamos (ngspice 47 o
LTspice), y si su origen es el fabricante. Si no compila, se documenta y se usa el behavioral.

## Resumen

| Pieza | Origen | Formato | ¿Entra? | Motivo |
|---|---|---|---|---|
| LM5164-Q1 | TI (oficial) | PSpice, `snvmbp2.zip` | **No** | Usa `IF()`, `LIMIT()` y `&` lógico; ngspice 47 aborta con `no such function 'if'` en la línea 351. No es portable sin reescribir 10 expresiones ABM. |
| IRFP4568PBF | Infineon (oficial) | PSpice `.lib` por familia | **No** | Misma familia de extensiones ABM; el behavioral validado (`modelo_spice.py`) cubre Rds_on y capacitancias para el diseño. |
| VS-25TTS16 | Vishay | — | **No** | Vishay no publica modelo SPICE. ngspice 47 de Arch no trae el dispositivo SCR nativo (`unknown subckt: x1 ... scr`). Además el V7 cambió el interruptor a MOSFET. |
| AMC3301 | TI | — | **No hay** | TI no publica modelo SPICE de amplificadores aislados; se modela con la plantilla `amplificador` (validada, ganancia 8,2). |
| ADS131M04 | TI | — | **No hay** | ADC; no se simula en SPICE. Su error se presupuesta con la skill `error-budget`. |

## Evidencia del intento con LM5164-Q1

```
$ curl -sL -o snvmbp2.zip https://www.ti.com/lit/zip/snvmbp2
$ unzip -l snvmbp2.zip
  LM5164-Q1_PSPICE_TRANS/LM5164-Q1_TRANS.LIB
$ ngspice -b test_lm5164.cir
Error: no such function 'if' at line 351
ERROR: fatal error in ngspice, exit(1)
```

El archivo se conserva en `LM5164-Q1_TRANS_PSPICE.LIB` como referencia y para el día que se use
PSpice for TI o LTspice con adaptación. **No se usa en netlists del proyecto.**

## Qué sí entra

1. **`panel_fv.lib`** — modelo propio, validado contra datasheet (PASS STC y G/T).
2. **`modelo_spice.py`** — modelos behavioral por familia, validados con PASS/FAIL numérico.
3. **Dispositivos nativos de ngspice** — `D`, `Q`, `M`, `SW`, `E`, `G`, `B`; sin extensiones ABM.

## Criterio para el futuro

- Si el fabricante publica un modelo **PSpice** y el proyecto se simula en ngspice, se prueba
  primero en un netlist mínimo. Si falla por `IF`/`LIMIT`/`&`, no se adapta a mano: se pide el
  modelo en LTspice o se usa el behavioral.
- Si el fabricante publica **IBIS**, sirve para integridad de señal, no para SPICE transitorio.
- Un modelo adaptado a mano deja de ser "oficial" y baja a nivel B/C: hay que validarlo igual que
  el behavioral.
