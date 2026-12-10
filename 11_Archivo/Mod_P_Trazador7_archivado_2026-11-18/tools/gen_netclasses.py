"""Escribe netclasses y asignaciones en el formato de KiCad 10 (.kicad_pro)."""
import json
from pathlib import Path

p = Path.home()/"Projects/Trazador/Mod_P_Trazador7/kicad/Mod_P_Trazador7.kicad_pro"
d = json.loads(p.read_text())

def nc(name, desc, clearance, track, via_d=0.8, via_drill=0.4, diffw=0.25, diffg=0.25):
    return {
        "name": name, "description": desc,
        "clearance": clearance, "track_width": track,
        "via_diameter": via_d, "via_drill": via_drill,
        "microvia_diameter": 0.3, "microvia_drill": 0.1,
        "diff_pair_width": diffw, "diff_pair_gap": diffg,
        "wire_width": 0.15, "bus_width": 12,
        "line_style": 0, "pcb_color": None, "schematic_color": None,
    }

classes = [
    nc("Default", "Señales lentas y control", 0.2, 0.25),
    nc("HV_Panel", "PANEL+, entrada 100 V: 3 mm y 1 mm de clearance", 1.0, 3.0, 1.2, 0.6, 0.3, 0.4),
    nc("Banco", "BANCO+, BANCO-, shunt: 30 A de pulso", 1.0, 3.0, 1.2, 0.6, 0.3, 0.4),
    nc("P12V_Gate", "Salidas de driver a compuerta", 0.5, 0.5, 0.8, 0.4, 0.3, 0.3),
    nc("A3V3", "3,3 V digital", 0.2, 0.4, 0.8, 0.4, 0.25, 0.25),
    nc("Analog_Diff", "Pares diferenciales AMC a ADC", 0.2, 0.3, 0.7, 0.3, 0.3, 0.25),
    nc("SPI", "SPI del ADC y del TFT", 0.2, 0.25, 0.7, 0.3, 0.25, 0.2),
]

assign = []
def add(cls, net):
    assign.append({"netclass": cls, "net": net})

for n in ("PANEL+",): add("HV_Panel", n)
for n in ("BANCO+", "BANCO-", "SHUNT_HI", "SHUNT_LO"): add("Banco", n)
for n in ("GATE_Q1", "GATE_Q2", "MCU_GQ1", "MCU_GQ2", "+12V_Q1", "+12V_Q2", "SRC_COM"): add("P12V_Gate", n)
for n in ("+3V3", "+3V3_ISO", "+12V_SYS", "HLDO_OUT", "LDO_OUT", "CAP_ADC", "CLK_8192"): add("A3V3", n)
for n in ("AMC_INP", "AMC_INN", "V_OUTP", "V_OUTN", "I_OUTP", "I_OUTN",
          "AIN0P_F", "AIN0N_F", "AIN1P_F", "AIN1N_F"): add("Analog_Diff", n)
for n in ("ADC_SCLK_F", "ADC_DIN_F", "ADC_DOUT_F", "ADC_CS", "ADC_DRDY", "ADC_SYNC",
          "TFT_SCK", "TFT_MOSI", "TFT_CS", "TFT_DC"): add("SPI", n)

d.setdefault("net_settings", {})
d["net_settings"]["classes"] = classes
d["net_settings"]["netclass_assignments"] = assign
d["net_settings"]["meta"] = {"version": 4}
# limpia la clave duplicada de design_settings para no confundir a KiCad
d["board"]["design_settings"].pop("net_classes", None)

p.write_text(json.dumps(d, indent=2, ensure_ascii=False))
print("netclasses:", len(classes), "asignaciones:", len(assign))
