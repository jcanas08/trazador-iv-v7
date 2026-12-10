# QA visual P2a — colocación

**Fecha:** 2026-12-10 · **Artefactos:** `top.png`, `bottom.png`, `top3d.png`, `DRC_P2A.rpt`.
**Método:** render 2D desde SVG (2200 px) y 3D con `kicad-cli pcb render` (1800×1400, quality
high); revisión con visión y verificación programática de bboxes.

## Checklist

- [x] Contorno cerrado en las cuatro caras.
- [x] 4 agujeros M3 dentro del contorno y libres de componentes.
- [x] Sin solapes de courtyards (DRC 0).
- [x] Sin clearance/shorting (DRC 0).
- [x] Componentes dentro del contorno: 278/279; J5 (SMA edge) sobresale 9,6 mm por diseño.
- [x] Bloques separados: potencia izquierda, sensado abajo-izquierda, MCU arriba-derecha,
      alimentación derecha, test points columna derecha.
- [x] Conectores de borde accesibles: J10/J11/F1 izquierda, J4/J5 arriba-derecha.
- [x] Render 3D sin colisiones evidentes.
- [ ] Revisión de creepage HV/control, Kelvin y guard ring: pendiente P2b.
- [ ] Keepout de antena: pendiente P2b (J5 en el borde, pero la zona libre no está dibujada).
- [ ] Serigrafía: 199 warnings de recorte; limpiar en P2b.

## Observaciones

1. La mitad derecha se ve menos densa en 2D porque el marco de la hoja A4 incluye margen; el
   render 3D confirma que la placa está ocupada de forma uniforme.
2. J5 es un SMA edge-mount: su cuerpo sale del contorno; es correcto, pero el keepout mecánico
   debe respetarse en el cerramiento.
3. Los electrolíticos C58-C60 se ven elevados en 3D por el modelo; la huella es snap-in y la
   altura real es la del componente.
4. No se evalúa ruteo: el PCB está colocado y sin pistas; los 499 unconnected son la lista de
   trabajo de P2b.
