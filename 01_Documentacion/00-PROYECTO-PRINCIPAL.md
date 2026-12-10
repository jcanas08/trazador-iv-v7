---
title: Trazador de Curvas I-V Capacitivo — Proyecto Principal
tags:
  - project/iv-tracer
  - overview
  - solar
  - documentation
status: completo
version: 4
date: 2026-06-29
aliases:
  - Trazador I-V
  - TrazadorIV
  - IV Tracer
  - Proyecto Principal
---

# Trazador de Curvas I-V Capacitivo

> **Nota de vigencia (2026-12-10).** Este documento describe el concepto V6 (XIAO ESP32-C3 +
> INA228, objetivo <50 USD). La arquitectura vigente es V7-A: ESP32-S3 + AMC3301/AMC1311B +
> ADS131M04, placa única P+S+C+X de 150×230 mm. Ver `README.md`, `00_Gestion/ESTADO_V7.md` y
> `07_Diseno_V7/REQUISITOS_V7.md`. El texto se conserva como teoría y contexto histórico.

> [!abstract] Resumen en una frase
> Un instrumento de bajo costo (objetivo < 50 USD por placa) que mide automáticamente la **curva de corriente contra voltaje (curva I-V)** de un panel solar fotovoltaico usando un **capacitor como carga electrónica**, un microcontrolador **XIAO ESP32-C3** y un sensor de potencia de precisión **INA228**.

> 📌 **Foto de campo:** fotografía del trazador midiendo un panel solar en campo: ![[002.jpg]]

---

## 1. ¿Qué es y para qué sirve?

Un panel solar no entrega siempre la misma potencia: su comportamiento se describe mediante una **curva I-V** (corriente frente a voltaje). Esa curva nos dice cuánta energía puede dar el panel y si está sano o degradado.

Medir esa curva normalmente requiere equipos comerciales que cuestan entre **$1,000 y $12,000 USD**. Este proyecto construye un instrumento equivalente, didáctico y abierto, por una fracción del costo (presupuesto de PCB ≈ $30,20 USD, objetivo < $50 USD por placa).

El principio físico es sencillo: cuando se conecta un **capacitor electrolítico** descargado a un panel solar, el capacitor se va cargando desde 0 V hasta el voltaje de circuito abierto (Voc) del panel. Durante esa carga, el voltaje y la corriente recorren **todos los puntos de la curva I-V de forma natural**. Si tomamos muchas muestras rápidas durante ese instante, reconstruimos la curva completa.

> [!info] El "barrido" dura milisegundos
> Toda la curva se captura mientras el capacitor se carga (decenas a cientos de milisegundos). Por eso el sistema necesita un sensor rápido (INA228) y un microcontrolador capaz de muestrear a alta velocidad.

---

## 2. Parámetros que extrae de la curva

De cada curva I-V medida, el sistema obtiene los indicadores que definen la salud y el rendimiento de un panel:

| Parámetro | Significado | Por qué importa |
|---|---|---|
| **Voc** | Voltaje de circuito abierto | Voltaje máximo sin carga |
| **Isc** | Corriente de cortocircuito | Corriente máxima |
| **Vmpp** | Voltaje en el punto de máxima potencia (MPP) | Donde el panel entrega más potencia |
| **Impp** | Corriente en el MPP | Corriente óptima de trabajo |
| **Pmax** | Potencia máxima (MPP) | La potencia real disponible |
| **FF** | Factor de llenado (fill factor) | Calidad/forma de la curva |

> [!note] Terminología
> El **punto de máxima potencia (MPP, Maximum Power Point)** es el "punto dulce" de la curva donde el producto voltaje × corriente es máximo. Es el dato más valioso del ensayo.

---

## 3. Objetivos del proyecto

> [!success] Objetivo general
> Diseñar y construir un trazador de curvas I-V capacitivo, portátil, aislado y de bajo costo para caracterizar paneles solares de hasta **800 W** en campo, con error de medición objetivo **< 3 %** y precisión en el MPP **± 0,3 %**.

**Objetivos específicos:**

- Implementar la **carga capacitiva controlada** (carga/descarga) como método de barrido de la curva.
- Medir voltaje y corriente con alta precisión usando el **INA228** (ADC de 20 bits).
- Garantizar **aislamiento galvánico** entre la etapa de control (3,3 V) y la etapa de potencia (panel, hasta decenas de voltios y amperios).
- Almacenar los datos en **MicroSD** (formato CSV) y mostrarlos en una **pantalla OLED**.
- Permitir actualización de firmware por aire (**OTA**) y comunicación por **UART/JSON** con un programa de análisis en PC.
- Mantener el costo total **por debajo de $50 USD por placa** (cotización de PCB ≈ $30,20 USD).

---

## 4. Arquitectura del sistema (vista de alto nivel)

![[Curve_Tracer_VI-schematic-3.pdf]]

Los detalles eléctricos completos están en [[01-DESARROLLO-HARDWARE]]. La teoría de funcionamiento y la máquina de estados que orquesta el ensayo están en [[02-DESARROLLO-TEORIA-FIRMWARE]].

---

## 5. Mapa de la documentación

Esta bóveda (vault) de Obsidian está organizada por niveles de profundidad técnica para que cualquier lector entre por donde necesite:

| Documento                          | Contenido                                                                                 | Nivel                  |
| ---------------------------------- | ----------------------------------------------------------------------------------------- | ---------------------- |
| [[00-PROYECTO-PRINCIPAL]] (Actual) | Visión general, objetivos, mapa                                                           | 1 — introductorio      |
| [[01-DESARROLLO-HARDWARE]]         | Esquemáticos, componentes, etapa de potencia, PCB, térmica, BOM                           | 2 — diseño electrónico |
| [[02-DESARROLLO-TEORIA-FIRMWARE]]  | Teoría de la carga capacitiva, máquina de estados (FSM), configuración INA228, protocolos | 2-3 — avanzado         |
| [[03-CODIGO-FIRMWARE]]             | Evolución del firmware v1→v6, changelogs, funciones clave                                 | 2 — implementación     |
| [[04-SOFTWARE-ANALYZER]]           | Aplicación de escritorio "TrazadorIV Analyzer"                                            | 1-2 — software PC      |
| [[05-REFERENCIAS-CENTRALIZADAS]]   | Datasheets, papers, enlaces                                                               | 0 — referencia         |
| [[Obsidian-Setup-Guide]]           | Cómo está montada y navegar esta bóveda                                                   | — meta                 |

---

## 6. Contexto académico

> [!quote] Origen del proyecto
> Desarrollado en la **Universidad Autónoma de Manizales (UAM)**, dentro del **Semillero de Energías Renovables**.

**Autores:**

- Juan Esteban Cañas Gómez
- Iván Alberto Arias Galvis
- Juan Camilo Velásquez Micolta

El proyecto se documenta de forma integral en un artículo técnico-académico ([[05-REFERENCIAS-CENTRALIZADAS#4. Bibliografía académica|ver referencia]]).

---

## 7. Impactos del proyecto

> [!success] Aportes esperados del trazador I-V

**Impactos tecnológicos:**

- Instrumento de caracterización fotovoltaica **abierto, portátil y aislado**, replicable con componentes comerciales.
- Método de **carga capacitiva** que captura la curva I-V completa en milisegundos, sin cargas electrónicas costosas.
- Plataforma extensible (firmware OTA + software de análisis en PC) para futuras mejoras (telemetría, diagnóstico automático).

**Impactos académicos:**

- Herramienta didáctica para la enseñanza de energía solar, electrónica de potencia e instrumentación en la UAM.
- Base para trabajos de grado, semilleros y artículos (presentado en el **XVIII RREDSI — Nodo Caldas**).
- Documentación integral reutilizable para formación de nuevos integrantes del semillero.

**Impactos económicos:**

- Reduce el costo de caracterización de paneles de **$1,000–$12,000 USD** (equipos comerciales) a **< $50 USD por placa**.
- Facilita el mantenimiento predictivo de instalaciones fotovoltaicas a bajo costo.

**Impactos sociales / ambientales:**

- Apoya la adopción de **energías renovables** al facilitar el diagnóstico de paneles en comunidades y zonas rurales.
- Promueve la cultura de **mantenimiento y aprovechamiento eficiente** de instalaciones solares.

> 📌 **Foto del prototipo:** Fotografía del prototipo físico (protoboard y placa perforada verde):
> ![[004.jpg|315]]

---

## 8. Estado actual y evolución

El firmware ha seguido un **desarrollo en espiral** a lo largo de seis versiones (ver detalle en [[03-CODIGO-FIRMWARE#Línea de tiempo de versiones]]):

- **v1–v2:** prototipos sobre STM32 (equipo anterior), concepto capacitivo básico.
- **v3–v4:** migración a ESP32-C3, driver del INA228, pantalla OLED.
- **v5–v6:** aislamiento galvánico, PCB en KiCad, máquina de estados con diagnóstico y trazado.

> [!warning] Corrección conceptual clave del firmware actual
> En versiones tempranas se muestreaba la curva durante la **descarga** del capacitor. La versión vigente corrige esto: **el muestreo debe ocurrir durante la CARGA** (cuando el capacitor va de 0 V a Voc), que es cuando realmente se recorre la curva I-V física del panel. Ver [[02-DESARROLLO-TEORIA-FIRMWARE#2. El barrido ocurre en la CARGA, no en la descarga]].

> 📌 **Versión:** El número de versión física es la versión 6 y el numero de versión del software es la versión 3.2.

## 9. Resultados

### 9.1 Panel Usado
Se uso un panel solar perteneciente al laboratorio de energías renovables, se adjunta documentación y valores teóricos propuestos por el fabricante:

![[RESUN_PF150P.pdf]]

> [!tip] Datos del panel de referencia (150 W) usados en validación
> Voc 22.68V · Isc 8.82A · Vmpp 18.54V · Impp 8.09A. Objetivo de error < 3 % y MPP ± 0,3 %. Ver [[00-PROYECTO-PRINCIPAL#3. Objetivos del proyecto]].

### Reporte Final
Como resultado podemos ver que en el reporte generado por el software CurveTracer Analyzer (Más detalles en: [[04-SOFTWARE-ANALYZER]]) se obtienen resultados altamente coherentes con las formas teóricas estimadas que pertenecen a las graficas, adicionando algunos otros resultados.

Se debe de tener en cuenta de que al no ser la versión terminada del software no se pueden ver los valores exactos pero el error esperado es mínimo, también se debe de tener en cuenta que el propio software tiene un sistema de filtrado de datos anómalos y suavizado de datos automático, estas configuraciones se pueden cambiar según si es necesario o no.

Teniendo en cuenta lo anterior se puede observar que las graficas de resultados en el informe generado están bien implementadas y se puede dejar como una nota la mejora de la precisión de la cuadricula y el marcado automático del punto MPPT (vea los detalles en: [[00-PROYECTO-PRINCIPAL#2. Parámetros que extrae de la curva]]) para una implementación y actualización posterior del sistema

![[Reporte_TrazadorIV_20260701_002749.pdf]]