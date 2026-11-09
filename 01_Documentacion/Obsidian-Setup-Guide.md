---
title: Guía de Configuración de la Bóveda Obsidian — Trazador I-V
tags:
  - project/iv-tracer
  - meta
  - obsidian
  - setup
status: completo
version: 2
date: 2026-06-29
aliases:
  - Setup Obsidian
  - Guía de la Bóveda
  - Vault Guide
---
# Guía de Configuración de la Bóveda Obsidian

> [!info] Propósito
> Cómo está organizada esta documentación y cómo sacarle el máximo provecho en Obsidian. Empieza siempre por [[00-PROYECTO-PRINCIPAL]].

---

## 1. Estructura de carpetas recomendada

```
Trazador-IV/                  ← carpeta raíz de la bóveda
├── 00-PROYECTO-PRINCIPAL.md
├── 01-DESARROLLO-HARDWARE.md
├── 02-DESARROLLO-TEORIA-FIRMWARE.md
├── 03-CODIGO-FIRMWARE.md
├── 04-SOFTWARE-ANALYZER.md
├── 05-REFERENCIAS-CENTRALIZADAS.md
├── Obsidian-Setup-Guide.md          (este archivo)
│
├── Datasheets/                ← PDFs de componentes (1 subcarpeta por referencia, p. ej. INA228AIDGSR(Ina228)/)
├── 3D/                        ← modelos 3D STEP/STL/WRL (misma estructura por referencia)
├── Firmware/                  ← archivos .ino / .txt del código fuente
├── KiCad/                     ← proyecto Curve_Tracer_IV: esquemáticos y layout exportados a PDF
├── LTspice/                   ← simulaciones .asc / .raw y capturas
├── Imagenes/                  ← capturas, fotos del prototipo y de campo, diagramas
└── Canvas/                    ← lienzos visuales (.canvas)
```

> [!tip] Numeración con prefijos
> El prefijo numérico (`00-`, `01-`…) mantiene los documentos ordenados en el explorador de archivos y comunica la ruta de lectura sugerida.

---

## 2. Convención de enlaces internos

Usa **enlaces internos de Obsidian** para conectar todo. Sintaxis:

- A un archivo: `[[01-DESARROLLO-HARDWARE]]`
- A una sección concreta: `[[02-DESARROLLO-TEORIA-FIRMWARE#5. Máquina de estados finita (FSM)]]`
- Con texto alternativo: `[[05-REFERENCIAS-CENTRALIZADAS#1. Datasheets de componentes (inventario del proyecto)|datasheet del INA228]]`

> [!important] Regla anti-redundancia
> La documentación está consolidada: cada hecho vive en **un solo lugar autoritativo** y los demás documentos lo **enlazan**. Ejemplos de fuentes únicas de verdad:
> - Configuración del INA228 → [[02-DESARROLLO-TEORIA-FIRMWARE#4. Configuración autoritativa del INA228]]
> - Mapa de pines → [[01-DESARROLLO-HARDWARE#6. Mapa de pines (XIAO ESP32-C3)]]
> - Enlaces y datasheets → [[05-REFERENCIAS-CENTRALIZADAS]]
>
> Si necesitas un dato que ya existe en otro documento, **enlázalo**; no lo copies.

---

## 3. Sistema de etiquetas (tags)

Todas las notas comparten el tag raíz `project/iv-tracer`. Tags temáticos por documento:

| Tag | Uso |
|---|---|
| `#project/iv-tracer` | Toda la bóveda (filtro maestro) |
| `#hardware` | Electrónica, PCB, componentes |
| `#firmware` / `#code` | Software embebido |
| `#theory` | Fundamentos físicos y FSM |
| `#ina228` | Específico del sensor |
| `#references` / `#datasheets` | Referencias |
| `#software` | Analyzer de escritorio |
| `#meta` | Documentación sobre la documentación |

Estados (en el frontmatter `status:`): `completo`, `en-desarrollo`, `pendiente`.

> [!tip] Búsquedas útiles
> - `tag:#project/iv-tracer status:pendiente` → todo lo que falta por documentar.
> - Buscar `📌` → localiza todos los marcadores de contenido pendiente.
> - Buscar `⚠️ CONFLICTO` → localiza conflictos por resolver entre fuentes.

---

## 4. Lienzo (Canvas)

`Canvas/Trazador-IV-Mapa.canvas` Nos da vista visual del proyecto. Con disposición:

![[Trazador-IV-Mapa.canvas]]

Úsalo para arrastrar las notas como tarjetas y dibujar flechas que reflejen las dependencias (p. ej., 03-Código → 02-Teoría → 01-Hardware).

---

## 5. Plugins recomendados

### Plugins del núcleo (activar)
- **Graph view** — visualiza la red de enlaces entre las 7 notas.
- **Outline** — navegación rápida por encabezados dentro de cada documento.
- **Tags pane** — filtra por estado y tema.
- **Canvas** — para el mapa visual del punto 4.
- **Page preview** — vista previa al pasar el cursor sobre un enlace.

### Plugins de la comunidad (opcionales pero útiles)
| Plugin | Para qué |
|---|---|
| **Dataview** | Tablas automáticas, p. ej. listar todas las notas con `status: pendiente` |
| **Admonition / Callout** | Refuerza los callouts `> [!warning]`, `> [!danger]`, etc. (Obsidian ya los soporta de forma nativa) |
| **Excalidraw** | Dibujar diagramas de circuito y bloques a mano |
| **Code styler** | Mejora el resaltado de los bloques ```cpp / ```python |
| **PDF++ / Annotator** | Anotar los datasheets de la carpeta `Datasheets/` |

> [!example] Consulta Dataview de pendientes
> ```dataview
> TABLE status, version FROM #project/iv-tracer  WHERE status = "en-desarrollo"
> ```

---

## 6. Convenciones de contenido usadas en esta bóveda

| Elemento | Sintaxis | Significado |
|---|---|---|
| Frontmatter YAML | `--- title/tags/status/version/date/aliases ---` | Metadatos de cada nota |
| Callout de aviso | `> [!warning]` | Precaución importante |
| Callout de peligro | `> [!danger]` | Riesgo eléctrico/seguridad |
| Callout de bug | `> [!bug]` | Defecto conocido por corregir |
| Marcador pendiente | `> 📌 **Pendiente:**` | Falta material por anexar |
| Marcador de conflicto | `⚠️ CONFLICTO: Doc A dice X, Doc B dice Y → verificar` | Contradicción entre fuentes |
| Código | ```` ```cpp ```` / ```` ```python ```` | Bloques con resaltado por lenguaje |
| Fórmulas | `\( ... \)` y `\[ ... \]` | Matemáticas (MathJax) |

---

## 7. Cómo empezar a navegar

1. Abre [[00-PROYECTO-PRINCIPAL]] para la visión general.
2. Según tu interés, salta a [[01-DESARROLLO-HARDWARE]], [[02-DESARROLLO-TEORIA-FIRMWARE]] o [[03-CODIGO-FIRMWARE]].
3. Abre el **Graph view** para ver cómo se conecta todo.
