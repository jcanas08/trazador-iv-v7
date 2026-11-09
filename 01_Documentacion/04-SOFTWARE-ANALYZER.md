---
title: TrazadorIV Analyzer — Software de Escritorio
tags:
  - project/iv-tracer
  - software
  - desktop-app
  - analyzer
  - python
status: en-desarrollo
version: 4
date: 2026-06-29
aliases:
  - Analyzer
  - TrazadorIV Analyzer
  - Software PC Trazador
  - Curve Analyzer
---

# TrazadorIV Analyzer — Software de Escritorio

> [!info] Contexto
> Aplicación de PC (Windows 10/11) que **lee, visualiza y analiza** los registros generados por el instrumento. El firmware que produce esos datos está en [[03-CODIGO-FIRMWARE]]; el protocolo de comunicación y el formato de log en [[02-DESARROLLO-TEORIA-FIRMWARE#8. Protocolos de comunicación]].


---

## 1. ¿Qué es el TrazadorIV Analyzer?

Es una **aplicación de escritorio portátil** (un único `.exe`, sin instalación) que el usuario abre en su PC para:

- **Cargar** un archivo de registro `.txt` exportado por el instrumento (vía MicroSD o capturado por UART).
- **Reconstruir y graficar** las curvas I-V, P-V y las series temporales de voltaje y potencia.
- **Calcular y anotar** los parámetros del ensayo: Voc, Isc, Vmpp, Impp, Pmpp y factor de llenado (FF).
- **Mostrar un panel de diagnóstico** del estado de los subsistemas (INA228, OLED, SD, WiFi) y la secuencia de la máquina de estados.
- **Exportar** cada gráfica o un reporte completo en **PNG / JPG / PDF**.

---

## 2. Arquitectura del proyecto

El Analyzer está escrito en **Python 3.11+** y empaquetado con **PyInstaller**. Estructura de carpetas del código fuente:

```
TrazadorIV-Analyzer/
├── main.py                 # Punto de entrada: lanza MainWindow
├── parser.py               # Parseo del log .txt → ParsedData (Etapa 1)
├── charts.py               # ChartManager: genera las 5 figuras Matplotlib (Etapa 2)
├── exporter.py             # Exportación a PNG/JPG/PDF (Etapa 3)
├── ui/
│   ├── main_window.py      # Ventana principal CustomTkinter (Etapa 2)
│   ├── chart_window.py     # Ventana desacoplable de una gráfica (Etapa 4)
│   └── diag_panel.py        # Panel de diagnóstico de subsistemas
├── assets/
│   └── icon.ico            # Icono de la aplicación
├── requirements.txt        # Dependencias (pinned)
└── build.spec              # Receta de empaquetado PyInstaller
```

> [!note] Desarrollo por etapas
> El software se construyó en **6 etapas incrementales**: (1) scaffold + parser, (2) charts + ventana principal, (3) exportación, (4) ventana desacoplable, (5–6) empaquetado y pulido. La numeración de etapas proviene del historial de desarrollo del Analyzer.

---

## 3. Pila tecnológica

| Capa | Tecnología | Detalle |
|---|---|---|
| Lenguaje | **Python 3.11+** | Sintaxis moderna (`tuple[Figure, Axes]`, `list[int] \| None`) |
| Interfaz gráfica (GUI) | **CustomTkinter** | Tema oscuro, pestañas, sidebar fija de 280 px |
| Graficación | **Matplotlib** (API orientada a objetos) | Backend **TkAgg** (`FigureCanvasTkAgg`), estilo `dark_background`, **DPI = 120** |
| Datos | **pandas** | `DataFrame` con las muestras de las curvas |
| Empaquetado | **PyInstaller** | Genera el `.exe` portátil para Windows 10/11 |

> [!important] Restricción de dependencias
> Solo se permiten las librerías ya declaradas en `requirements.txt`. No introducir librerías nuevas sin actualizar ese archivo.
> ```PyInstaller==6.20.0
matplotlib==3.10.9
customtkinter==5.2.2
pandas==3.0.1
numpy==2.3.0
Pillow==11.0.0
pytest==8.0.0
> ```

### 3.1 Paleta de colores de la interfaz

| Constante | Hex | Uso |
|---|---|---|
| `COLOR_BG_MAIN` | `#1a1a2e` | Fondo principal (azul marino profundo) |
| `COLOR_BG_SEC` | `#16213e` | Fondo secundario (sidebar, barra de estado) |
| `COLOR_ACCENT` | `#0f3460` | Acento (botones secundarios, hover) |
| `COLOR_HIGHLIGHT` | `#e94560` | Realce (botón de carga, pestaña activa) |

Las gráficas usan además una paleta de hasta 10 colores que se repite cíclicamente para distinguir curvas:
`#00b4d8`, `#e94560`, `#f4a261`, `#2a9d8f`, `#e76f51`, `#a2d2ff`, `#ffb703`, `#8338ec`, `#fb8500`, `#06d6a0`.

---

## 4. Modelo de datos — `ParsedData`

`parser.py` convierte el log crudo en un objeto `ParsedData` que alimenta toda la aplicación.

| Atributo | Tipo | Contenido |
|---|---|---|
| `firmware_version` | `str` | Versión del firmware detectada en el log |
| `df` | `pandas.DataFrame` | Muestras de todas las curvas |
| `mpp_results` | `dict` | Por curva: `vmpp, impp, pmpp, voc, isc, ff` |
| `diagnostics` | `dict` | Estado por subsistema: `INA228, OLED, SD, WiFi` ∈ `OK / FAIL / STANDBY / UNKNOWN` |
| `state_sequence` | `list[str]` | Secuencia de estados de la FSM (p. ej. `BOOT → SETUP → IDLE → TRACING`) |

### 4.1 Columnas del DataFrame (`df`)

> [!warning] ⚠️ CONFLICTO de nomenclatura de columnas
> El **DataFrame interno del Analyzer** usa nombres de columna **de una sola letra**:
>
> | Columna | Significado |
> |---|---|
> | `c` | ID de curva |
> | `s` | índice de muestra |
> | `t` | tiempo (s) |
> | `v` | voltaje (V) |
> | `i` | corriente (A) |
> | `p` | potencia (W) |
>
> En cambio, el **CSV que guarda el firmware en la MicroSD** usa nombres largos: `cycle, phase, sample, timestamp_us, vbus_V, ishunt_A, power_W, vshunt_uV, temp_C` (ver [[02-DESARROLLO-TEORIA-FIRMWARE#7. Formato de datos (CSV)]]).

### 4.2 Cálculo del factor de llenado (FF)

El factor de llenado se calcula por curva como:
$$
FF = \frac{V_{mpp} \cdot I_{mpp}}{V_{oc} \cdot I_{sc}} \
$$
y se muestra en la leyenda de la curva P-V (p. ej. `Curva 1 (FF: 0.72)`).

---

## 5. Formato del log de entrada (`.txt`)

El Analyzer lee un **archivo de texto mixto** que combina:

1. **Líneas de diagnóstico en texto plano** (estado de los subsistemas al arrancar).
2. **Eventos en formato JSON**, identificados por la clave `"evt"`:

| `evt` | Significado |
|---|---|
| `boot` | Arranque del firmware |
| `setup_done` | Inicialización completada |
| `state` | Cambio de estado de la FSM |
| `sample` | Muestra individual de la curva |
| `mpp` | Resultados del punto de máxima potencia de una curva |

Ejemplo de evento de muestra:

```json
{"evt":"sample","c":1,"s":12,"t":0.0123,"v":18.42,"i":4.91,"p":90.4}
```

> [!tip] Normalización del signo de la corriente
> El parser detecta si **todas** las corrientes son ≤ 0 (por convención de signo del firmware/shunt) y, en ese caso, **invierte el signo** para que las curvas se grafiquen en el primer cuadrante. Esto evita curvas "espejadas" según cómo esté cableado el shunt.

---

## 6. Las cinco gráficas (`charts.py` → `ChartManager`)

Todas las figuras se crean con `Figure(figsize=(8,5), dpi=120)`, fondo `#1a1a2e`, ejes `#16213e`, rejilla discontinua y `tight_layout()`. Cada método tolera `mpp_results` vacío (usa `.get(...)` con valores por defecto), de modo que **nunca se cae** aunque falten metadatos.

| # | Pestaña | Método | Qué grafica | Anotaciones |
|---|---|---|---|---|
| 1 | **I-V** | `current_voltage_curve()` | Corriente vs. Voltaje | Marca **Voc** e **Isc**, punto MPP |
| 2 | **P-V** | `power_voltage_curve()` | Potencia vs. Voltaje | Líneas punteadas a **Vmpp** y **Pmpp**, **FF** en la leyenda |
| 3 | **Potencia/t** | `power_time_series()` | Potencia vs. Tiempo | Línea horizontal en **Pmpp** |
| 4 | **Voltaje/t** | `voltage_time_series()` | Voltaje vs. Tiempo | Líneas en **Voc** (punteada) y **Vmpp** (discontinua) |
| 5 | **Diagnóstico** | `diagnostics_chart()` | Estado de subsistemas + secuencia de la FSM | Barras de color por estado (OK/FAIL/STANDBY/UNKNOWN) |

### 6.1 Código fuente — `charts.py`

> [!note] Código autoritativo
> Este es el código real del módulo de gráficos. Es la **fuente única** del módulo `charts.py`; no duplicar en otros documentos.

```python
# charts.py
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
import pandas as pd

class ChartManager:
    def __init__(self):
        # Aplicar el tema oscuro profesional
        plt.style.use('dark_background')
        # Colores para las curvas (hasta 10 curvas, luego se repiten)
        self.colors = ['#00b4d8', '#e94560', '#f4a261', '#2a9d8f', '#e76f51',
                       '#a2d2ff', '#ffb703', '#8338ec', '#fb8500', '#06d6a0']

    def _create_base_figure(self) -> tuple[Figure, plt.Axes]:
        """Crea la figura y ejes base con configuración estándar (DPI=120)."""
        fig = Figure(figsize=(8, 5), dpi=120)
        fig.patch.set_facecolor('#1a1a2e')
        ax = fig.add_subplot(111)
        ax.set_facecolor('#16213e')
        ax.grid(True, linestyle='--', alpha=0.3, color='#adb5bd')
        return fig, ax

    def _get_active_curves(self, df: pd.DataFrame, curve_filter: list[int] | None) -> list[int]:
        """Filtra los IDs de las curvas según el criterio dado."""
        if df.empty or 'c' not in df.columns:
            return []
        all_curves = df['c'].unique().tolist()
        if curve_filter is None:
            return all_curves
        return [c for c in all_curves if c in curve_filter]

    def current_voltage_curve(self, df, mpp_results, firmware_version, curve_filter=None) -> Figure:
        fig, ax = self._create_base_figure()
        ax.set_xlabel('Voltaje (V)', color='#adb5bd')
        ax.set_ylabel('Corriente (A)', color='#adb5bd')
        ax.set_title(f"Curva I-V — {firmware_version}", color='white', pad=15)
        if df.empty:
            ax.text(0.5, 0.5, "Sin datos de curvas", ha='center', va='center',
                    color='white', transform=ax.transAxes)
            return fig
        curves = self._get_active_curves(df, curve_filter)
        for idx, cid in enumerate(curves):
            curve_data = df[df['c'] == cid].sort_values(by='v')
            color = self.colors[idx % len(self.colors)]
            ax.plot(curve_data['v'], curve_data['i'], color=color, label=f'Curva {cid}', linewidth=2)
            if mpp_results and cid in mpp_results:
                res = mpp_results[cid]
                if 'vmpp' in res and 'impp' in res:
                    ax.plot(res['vmpp'], res['impp'], marker='o', color=color, markersize=6)
                voc, isc = res.get('voc', 0), res.get('isc', 0)
                ax.annotate(f'Voc={voc:.2f}V', xy=(voc, 0), xytext=(5, 5),
                            textcoords='offset points', fontsize=8, color=color)
                ax.annotate(f'Isc={isc:.2f}A', xy=(0, isc), xytext=(5, 5),
                            textcoords='offset points', fontsize=8, color=color)
        ax.tick_params(colors='#adb5bd')
        if curves:
            ax.legend(facecolor='#1a1a2e', edgecolor='#adb5bd', labelcolor='white')
        fig.tight_layout()
        return fig

    def power_voltage_curve(self, df, mpp_results, firmware_version, curve_filter=None) -> Figure:
        fig, ax = self._create_base_figure()
        ax.set_xlabel('Voltaje (V)', color='#adb5bd')
        ax.set_ylabel('Potencia (W)', color='#adb5bd')
        ax.set_title(f"Curva P-V — {firmware_version}", color='white', pad=15)
        if df.empty:
            ax.text(0.5, 0.5, "Sin datos de curvas", ha='center', va='center',
                    color='white', transform=ax.transAxes)
            return fig
        curves = self._get_active_curves(df, curve_filter)
        for idx, cid in enumerate(curves):
            curve_data = df[df['c'] == cid].sort_values(by='v')
            color = self.colors[idx % len(self.colors)]
            ff_text = ""
            if mpp_results and cid in mpp_results and 'ff' in mpp_results[cid]:
                ff_text = f" (FF: {mpp_results[cid]['ff']:.2f})"
            ax.plot(curve_data['v'], curve_data['p'], color=color,
                    label=f'Curva {cid}{ff_text}', linewidth=2)
            if mpp_results and cid in mpp_results:
                res = mpp_results[cid]
                vmpp, pmpp = res.get('vmpp', 0), res.get('pmpp', 0)
                ax.plot(vmpp, pmpp, marker='o', color=color)
                ax.vlines(vmpp, 0, pmpp, colors=color, linestyles='dashed', alpha=0.6)
                ax.hlines(pmpp, 0, vmpp, colors=color, linestyles='dashed', alpha=0.6)
        ax.tick_params(colors='#adb5bd')
        if curves:
            ax.legend(facecolor='#1a1a2e', edgecolor='#adb5bd', labelcolor='white')
        fig.tight_layout()
        return fig

    def power_time_series(self, df, mpp_results, curve_filter=None) -> Figure:
        fig, ax = self._create_base_figure()
        ax.set_xlabel('Tiempo (s)', color='#adb5bd')
        ax.set_ylabel('Potencia (W)', color='#adb5bd')
        ax.set_title("Potencia vs Tiempo", color='white', pad=15)
        if df.empty or 't' not in df.columns:
            return fig
        curves = self._get_active_curves(df, curve_filter)
        for idx, cid in enumerate(curves):
            curve_data = df[df['c'] == cid].sort_values(by='t')
            color = self.colors[idx % len(self.colors)]
            ax.plot(curve_data['t'], curve_data['p'], color=color, label=f'Curva {cid}', linewidth=1.5)
            if mpp_results and cid in mpp_results:
                pmpp = mpp_results[cid].get('pmpp', 0)
                ax.axhline(pmpp, color=color, linestyle='dashed', alpha=0.5)
        ax.tick_params(colors='#adb5bd')
        if curves:
            ax.legend(facecolor='#1a1a2e', edgecolor='#adb5bd', labelcolor='white')
        fig.tight_layout()
        return fig

    def voltage_time_series(self, df, mpp_results, curve_filter=None) -> Figure:
        fig, ax = self._create_base_figure()
        ax.set_xlabel('Tiempo (s)', color='#adb5bd')
        ax.set_ylabel('Voltaje (V)', color='#adb5bd')
        ax.set_title("Voltaje vs Tiempo", color='white', pad=15)
        if df.empty or 't' not in df.columns:
            return fig
        curves = self._get_active_curves(df, curve_filter)
        for idx, cid in enumerate(curves):
            curve_data = df[df['c'] == cid].sort_values(by='t')
            color = self.colors[idx % len(self.colors)]
            ax.plot(curve_data['t'], curve_data['v'], color=color, label=f'Curva {cid}', linewidth=1.5)
            if mpp_results and cid in mpp_results:
                voc, vmpp = mpp_results[cid].get('voc', 0), mpp_results[cid].get('vmpp', 0)
                ax.axhline(voc, color=color, linestyle='dotted', alpha=0.7)
                ax.axhline(vmpp, color=color, linestyle='dashed', alpha=0.7)
        ax.tick_params(colors='#adb5bd')
        if curves:
            ax.legend(facecolor='#1a1a2e', edgecolor='#adb5bd', labelcolor='white')
        fig.tight_layout()
        return fig

    def diagnostics_chart(self, diagnostics: dict, state_sequence: list[str]) -> Figure:
        fig, ax = self._create_base_figure()
        ax.set_title("Diagnóstico del Sistema", color='white', pad=15)
        ax.axis('off')
        status_colors = {
            'OK': '#00b4d8', 'FAIL': '#e63946',
            'STANDBY': '#ffb703', 'UNKNOWN': '#adb5bd'
        }
        y_pos = 0.8
        ax.text(0.1, 0.9, "Estado de Subsistemas:", color='white', fontsize=12,
                fontweight='bold', transform=ax.transAxes)
        if not diagnostics:
            diagnostics = {"INA228": "UNKNOWN", "OLED": "UNKNOWN", "SD": "UNKNOWN", "WiFi": "UNKNOWN"}
        for subsystem, status in diagnostics.items():
            color = status_colors.get(str(status).upper(), status_colors['UNKNOWN'])
            ax.add_patch(plt.Rectangle((0.1, y_pos - 0.05), 0.05, 0.06, color=color, transform=ax.transAxes))
            ax.text(0.18, y_pos - 0.02, f"{subsystem}: {status}", color='white',
                    fontsize=11, transform=ax.transAxes)
            y_pos -= 0.12
        ax.text(0.5, 0.9, "Secuencia de Estados:", color='white', fontsize=12,
                fontweight='bold', transform=ax.transAxes)
        seq_text = " \u2192\n".join(state_sequence) if state_sequence else "Sin datos"
        ax.text(0.5, 0.8, seq_text, color='#adb5bd', fontsize=10, va='top', transform=ax.transAxes)
        fig.tight_layout()
        return fig
```

---

## 7. Ventana principal (`ui/main_window.py`)

`MainWindow` (subclase de `ctk.CTk`) organiza la aplicación en tres zonas:

- **Sidebar izquierda (280 px fija):** título + versión, botón **"Cargar Archivo .txt"**, resumen de metadatos (archivo, FW, nº de curvas, nº de muestras), **filtro de curvas** (un checkbox por curva) y botón **"Alternar Tema"**.
- **Área central con pestañas (`CTkTabview`):** las cinco gráficas. Cada pestaña tiene su barra con botones **"Exportar"** y **"Abrir en ventana separada"**, más la barra de navegación de Matplotlib (`NavigationToolbar2Tk`) para zoom/pan.
- **Barra de estado inferior:** mensaje de estado y fecha/hora.

> [!tip] Prevención de fugas de memoria (TkAgg)
> Al re-renderizar las gráficas (p. ej. al cambiar el filtro de curvas), la app **destruye explícitamente** los canvas anteriores antes de crear los nuevos:
> ```python
> for canvas_widget in self.canvases.values():
>     canvas_widget.get_tk_widget().destroy()
> self.canvases.clear()
> ```
> Omitir esto provoca *ghosting* y un crecimiento severo de RAM (defecto conocido del backend TkAgg).

> [!note] Acceso seguro a metadatos
> La carga usa `getattr(self.parsed_data, 'campo', valor_por_defecto)` y `dict.get(...)` para no caer si el log viene incompleto (sin `mpp_results`, sin `diagnostics`, etc.).


---

## 8. Exportación (`exporter.py`)

| Formato | Mecanismo |
|---|---|
| **PNG / JPG** | `Figure.savefig(...)` de la gráfica activa |
| **PDF** | Reporte multipágina con `matplotlib.backends.backend_pdf.PdfPages` |

El flujo de exportación usa dos diálogos modales (`ctk.CTkToplevel`):

- `FormatSelectionDialog` — el usuario elige PNG / JPG / PDF.
- `ProgressDialog` — barra de progreso mientras se genera el archivo.

> [!example] Muestra del entorno grafico del Analyzer
> La captura muestran el diálogo **"Generando tabla de resultados"** la cual se da a partir de los datos ingresados al Analyzer en el .txt correspondiente

 ![[Pasted image 20260630115918.png|348]]

---

## 9. Ventana desacoplable (`ui/chart_window.py`)

El botón **"Abrir en ventana separada"** abre la gráfica seleccionada en una ventana independiente (`ctk.CTkToplevel`), útil para ver una curva en grande o en un segundo monitor mientras se compara con otra en la ventana principal.


---

## 10. Panel de diagnóstico (`ui/diag_panel.py`)

Componente que presenta el estado de los subsistemas leído del log. Se complementa con la gráfica de diagnóstico (§6) y con el diagnóstico de arranque del firmware ([[02-DESARROLLO-TEORIA-FIRMWARE#5. Máquina de estados finita (FSM)]]).

| Subsistema | Estados posibles |
|---|---|
| INA228 | OK / FAIL / UNKNOWN |
| OLED | OK / FAIL / UNKNOWN |
| SD | OK / FAIL / UNKNOWN |
| WiFi | OK / STANDBY / FAIL / UNKNOWN |

---

## 11. Empaquetado y distribución (`build.spec` + PyInstaller)

La app se distribuye como un **ejecutable portátil para Windows 10/11**, sin necesidad de instalar Python.

> [!warning] Errores comunes de empaquetado (resueltos)
> 1. **Recursos de CustomTkinter no encontrados:** al empaquetar, CustomTkinter no localiza sus temas `.json` ni sus fuentes → crash silencioso al iniciar. Solución: añadir los datos de CustomTkinter con `--add-data` (o el bloque `datas` de `build.spec`).
> 2. **Fuga de memoria/ghosting en TkAgg:** mitigado destruyendo los canvas previos (ver §7).
> 3. **UI borrosa por escalado DPI en Windows:** con escalado > 100 % o varios monitores, texto/UI se ven borrosos. Mitigación: `ctk.deactivate_automatic_dpi_awareness()` o `SetProcessDpiAwareness` vía CTypes.

---
## 12. Flujo de uso típico

```
1. Abrir TrazadorIV-Analyzer.exe (portátil, sin instalación).
2. Pulsar "Cargar Archivo .txt" y seleccionar el log del ensayo.
3. La app reconstruye las curvas y rellena los metadatos (FW, nº curvas, nº muestras).
4. Navegar por las pestañas: I-V, P-V, Potencia/t, Voltaje/t, Diagnóstico.
5. (Opcional) Filtrar curvas con los checkboxes de la sidebar.
6. (Opcional) Abrir una gráfica en ventana separada para inspección detallada.
7. Exportar la gráfica (PNG/JPG) o el reporte completo (PDF).
```

---

