# Generator schematic KiCad 10 untuk PLL Frequency Synthesizer (Kelompok 3 PSEA)
# Memakai simbol resmi library KiCad (4xxx, Device, Regulator_Linear, Connector...)
# yang di-embed ke lib_symbols, sehingga file bisa dibuka tanpa library tambahan.
import os, sys, math, uuid, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sx import parse, dump, find_sym

D = os.path.dirname(os.path.abspath(__file__))
PROJ = "PLL_Kelompok3"
KLIB = "C:/Program Files/KiCad/10.0/share/kicad/symbols/"
NS = uuid.UUID("6f1c2a52-6a3e-4d1b-9a43-1f5b1c0e7a10")
def U(s): return str(uuid.uuid5(NS, s))
ROOT = U("root")

# ------------------------------------------------------------------ library
LIBS = {}
def libsym(lib_id):
    if lib_id in LIBS: return LIBS[lib_id]
    lib, name = lib_id.split(":")
    e = find_sym(KLIB + lib + ".kicad_sym", name)
    assert e is not None, lib_id
    pins = {}
    def walk(x):
        if isinstance(x, list):
            if x and x[0] == "pin":
                at = [p for p in x if isinstance(p, list) and p[0] == "at"][0]
                nu = [p for p in x if isinstance(p, list) and p[0] == "number"][0][1][1]
                pins[nu] = (float(at[1]), float(at[2]), float(at[3]))
            for y in x: walk(y)
    walk(e)
    e2 = list(e); e2[1] = ("S", lib_id)           # rename top symbol "Lib:Name"
    LIBS[lib_id] = (e2, pins)
    return LIBS[lib_id]

def rot(px, py, a):
    r = math.radians(a)
    return (px*math.cos(r) - py*math.sin(r), px*math.sin(r) + py*math.cos(r))

def R(v): return round(v, 2)

OUT = []          # top-level items (strings)
PROP_ANG = [0]
PWR_N = [0]
FLG_N = [0]

def effects(size=1.27, justify=None, hide=False, bold=False):
    j = f" (justify {justify})" if justify else ""
    b = " (bold yes)" if bold else ""
    return f"(effects (font (size {size} {size}){b}){j})"

def prop(name, val, x, y, ang=0, hide=False, justify=None):
    ang = PROP_ANG[0]
    h = " (hide yes)" if hide else ""
    return f'(property "{name}" "{val}" (at {R(x)} {R(y)} {ang}){h} {effects(justify=justify)})'

def sym_inst(lib_id, ref, val, x, y, a=0, fp="", props=None, in_bom=True):
    e, pins = libsym(lib_id)
    uid = U("sym" + ref)
    s = [f'(symbol (lib_id "{lib_id}") (at {R(x)} {R(y)} {a}) (unit 1) (body_style 1)'
         f' (exclude_from_sim no) (in_bom {"yes" if in_bom else "no"}) (on_board yes) (in_pos_files yes) (dnp no) (uuid "{uid}")']
    for p in props: s.append(p)
    s.append(prop("Footprint", fp, x, y, hide=True))
    s.append(prop("Datasheet", "", x, y, hide=True))
    s.append(prop("Description", "", x, y, hide=True))
    for n in pins: s.append(f'(pin "{n}" (uuid "{U(ref+"pin"+n)}"))')
    s.append(f'(instances (project "{PROJ}" (path "/{ROOT}" (reference "{ref}") (unit 1))))')
    s.append(")")
    OUT.append("\n".join(s))

def wire(x1, y1, x2, y2):
    OUT.append(f'(wire (pts (xy {R(x1)} {R(y1)}) (xy {R(x2)} {R(y2)})) (stroke (width 0) (type default)) (uuid "{U(f"w{x1},{y1},{x2},{y2}")}"))')

def label(name, x, y, d):
    ang, just = {"r": (0, "left bottom"), "l": (180, "right bottom"),
                 "u": (90, "left bottom"), "d": (270, "right bottom")}[d]
    OUT.append(f'(label "{name}" (at {R(x)} {R(y)} {ang}) {effects(justify=just)} (uuid "{U(f"l{name}{x},{y}")}"))')

def noconn(x, y):
    OUT.append(f'(no_connect (at {R(x)} {R(y)}) (uuid "{U(f"nc{x},{y}")}"))')

def power(kind, x, y, d):
    """kind '+5V' / 'GND'; d = arah stub (simbol diorientasikan mengikuti arah)"""
    PWR_N[0] += 1
    ref = f"#PWR{PWR_N[0]:02d}"
    if kind == "GND": a = {"d": 0, "r": 90, "u": 180, "l": 270}[d]
    else:             a = {"u": 0, "l": 90, "d": 180, "r": 270}[d]
    off = rot(0, -3.81 if kind == "GND" else 3.81, a)
    sym_inst("power:" + kind, ref, kind, x, y, a,
             props=[prop("Reference", ref, x, y, hide=True),
                    prop("Value", kind, x + off[0]*1.0, y - off[1]*1.0 + (1.27 if kind=="GND" and d=="d" else 0) - (1.27 if kind!="GND" and d=="u" else 0))],
             in_bom=False)

def pwr_flag(x, y, net):
    FLG_N[0] += 1
    ref = f"#FLG{FLG_N[0]:02d}"
    sym_inst("power:PWR_FLAG", ref, "PWR_FLAG", x, y, 0,
             props=[prop("Reference", ref, x, y, hide=True), prop("Value", "PWR_FLAG", x, y - 3.81)],
             in_bom=False)
    wire(x, y, x, y + 5.08)
    if net == "GND": power("GND", x, y + 5.08, "d")
    else: label(net, x, y + 5.08, "d")

DIRS = {0: "r", 90: "u", 180: "l", 270: "d"}
def part(lib_id, ref, val, x, y, a=0, fp="", nets=None, stub=5.08, refpos=None, valpos=None, extra=None):
    e, pins = libsym(lib_id)
    PROP_ANG[0] = 0 if a in (0, 180) else (360 - a) % 360
    props = []
    if refpos is None:
        refpos = (x + 2.54, y - 1.27, "left bottom")
    if valpos is None:
        valpos = (x + 2.54, y + 1.27, "left top")
    props.append(prop("Reference", ref, refpos[0], refpos[1], justify=refpos[2]))
    props.append(prop("Value", val, valpos[0], valpos[1], justify=valpos[2]))
    for k, v in (extra or {}).items():
        props.append(prop(k, v, x, y, hide=True))
    sym_inst(lib_id, ref, val, x, y, a, fp=fp, props=props)
    PROP_ANG[0] = 0
    for n, (px, py, pa) in pins.items():
        rx, ry = rot(px, py, a)
        wx, wy = x + rx, y - ry
        oa = (pa + 180 + a) % 360
        d = DIRS[int(round(oa)) % 360]
        net = (nets or {}).get(n)
        if net == "-":
            continue
        if net is None:
            noconn(wx, wy); continue
        dx, dy = {"r": (1, 0), "l": (-1, 0), "u": (0, -1), "d": (0, 1)}[d]
        ex, ey = wx + dx*stub, wy + dy*stub
        wire(wx, wy, ex, ey)
        if net in ("GND", "+5V"): power(net, ex, ey, d)
        else: label(net, ex, ey, d)

def text(s, x, y, size=1.27, bold=False):
    OUT.append(f'(text "{s}" (exclude_from_sim no) (at {R(x)} {R(y)} 0) {effects(size, "left bottom", bold=bold)} (uuid "{U("t"+s+str(x)+str(y))}"))')

def rect(x1, y1, x2, y2):
    OUT.append(f'(rectangle (start {R(x1)} {R(y1)}) (end {R(x2)} {R(y2)}) (stroke (width 0) (type dash)) (fill (type none)) (uuid "{U(f"r{x1}{y1}")}"))')

# ------------------------------------------------------------------ footprints
FP_DIP = "Package_DIP:DIP-16_W7.62mm"
FP_R = "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P2.54mm_Vertical"
FP_CC = "Capacitor_THT:C_Disc_D3.0mm_W1.6mm_P2.50mm"
FP_CF = "Capacitor_THT:C_Rect_L7.2mm_W2.5mm_P5.00mm_FKS2_FKP2_MKS2_MKP2"
FP_CF1u = "Capacitor_THT:C_Rect_L7.2mm_W5.5mm_P5.00mm_FKS2_FKP2_MKS2_MKP2"
G = 2.54
def vR(ref, val, x, y, top, bot, fp=FP_R):
    part("Device:R", ref, val, x, y, 0, fp, {"1": top, "2": bot})
def vC(ref, val, x, y, top, bot, fp=FP_CC, pol=False):
    part("Device:C_Polarized" if pol else "Device:C", ref, val, x, y, 0, fp, {"1": top, "2": bot})

# ================================================================== CATU DAYA
rect(15.24, 22.86, 200.66, 68.58)
text("1. CATU DAYA  (input DC 9-12 V  ->  +5 V)", 17.78, 27.94, 1.8, True)
part("Connector:Barrel_Jack", "J1", "DC Jack 2.1mm (9-12V)", 27.94, 45.72, 0,
     "Connector_BarrelJack:BarrelJack_Horizontal", {"1": "-", "2": "GND"},
     refpos=(22.86, 39.37, "left bottom"), valpos=(17.78, 53.34, "left top"))
part("Device:D", "D1", "1N4007", 50.8, 43.18, 180, "Diode_THT:D_DO-41_SOD81_P5.08mm_Vertical_AnodeUp",
     {"2": "-", "1": "VIN"}, refpos=(50.8, 40.64, "bottom"), valpos=(50.8, 45.72, "top"))
wire(35.56, 43.18, 46.99, 43.18)
vC("C6", "100uF/25V", 71.12, 50.8, "VIN", "GND", "Capacitor_THT:CP_Radial_D6.3mm_P2.50mm", pol=True)
vC("C7", "100nF", 83.82, 50.8, "VIN", "GND")
part("Regulator_Linear:L7805", "U4", "L7805CV", 104.14, 45.72, 0,
     "Package_TO_SOT_THT:TO-220-3_Vertical", {"1": "VIN", "2": "GND", "3": "+5V"},
     refpos=(104.14, 39.37, "bottom"), valpos=(104.14, 41.91, "bottom"))
vC("C8", "100nF", 124.46, 50.8, "+5V", "GND")
vC("C9", "10uF/16V", 137.16, 50.8, "+5V", "GND", "Capacitor_THT:CP_Radial_D5.0mm_P2.00mm", pol=True)
vR("R10", "1k", 149.86, 50.8, "+5V", "LED_A")
part("Device:LED", "D2", "LED 3mm (POWER)", 162.56, 50.8, 90, "LED_THT:LED_D3.0mm",
     {"2": "LED_A", "1": "GND"}, refpos=(165.1, 49.53, "left bottom"), valpos=(165.1, 52.07, "left top"))
pwr_flag(182.88, 38.1, "VIN")
pwr_flag(195.58, 38.1, "GND")

# decoupling (dekat tiap IC)
rect(205.74, 22.86, 271.78, 68.58)
text("Kapasitor decoupling (taruh dekat pin VDD)", 208.28, 27.94, 1.5, True)
vC("C10", "100nF", 218.44, 50.8, "+5V", "GND")
vC("C11", "100nF", 238.76, 50.8, "+5V", "GND")
vC("C12", "100nF", 259.08, 50.8, "+5V", "GND")
text("C10 -> U1,  C11 -> U2,  C12 -> U3", 208.28, 33.02, 1.27)

# ================================================================== OSILATOR REFERENSI
rect(15.24, 76.2, 132.08, 193.04)
text("2. OSILATOR REFERENSI  32.768 kHz / 32 = 1024 Hz  (CD4060)", 17.78, 81.28, 1.8, True)
part("4xxx:4060", "U3", "CD4060BE", 50.8, 115.57, 0, FP_DIP,
     {"16": "+5V", "8": "GND", "11": "OSC_IN", "10": "OSC_OUT", "9": None, "12": "GND",
      "5": "REF_INT", "7": None, "4": None, "6": None, "14": None, "13": None, "15": None,
      "1": None, "2": None, "3": None},
     refpos=(53.34, 92.71, "left bottom"), valpos=(53.34, 139.7, "left top"))
vR("R5", "10M", 25.4, 167.64, "OSC_IN", "OSC_OUT")
vR("R6", "330k", 38.1, 167.64, "OSC_OUT", "XT")
part("Device:Crystal", "X1", "32.768kHz", 58.42, 167.64, 90, "Crystal:Crystal_C26-LF_D2.1mm_L6.5mm_Vertical",
     {"2": "OSC_IN", "1": "XT"}, refpos=(60.96, 166.37, "left bottom"), valpos=(60.96, 168.91, "left top"))
vC("C4", "22pF", 76.2, 167.64, "OSC_IN", "GND")
vC("C5", "22pF", 88.9, 167.64, "XT", "GND")
part("Connector_Generic:Conn_01x03", "JP1", "PILIH REF (1-2 int / 2-3 ext)", 106.68, 106.68, 0,
     "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical",
     {"1": "REF_INT", "2": "SIGIN", "3": "REF_EXT"},
     refpos=(109.22, 102.87, "left bottom"), valpos=(96.52, 113.03, "left top"))
part("Connector_Generic:Conn_01x02", "J2", "REF EKSTERNAL (0-5V)", 106.68, 129.54, 0,
     "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical",
     {"1": "EXT_IN", "2": "GND"}, refpos=(109.22, 127.0, "left bottom"), valpos=(96.52, 135.89, "left top"))
vR("R8", "1k", 106.68, 167.64, "EXT_IN", "REF_EXT")

# ================================================================== PLL CD4046
rect(137.16, 76.2, 264.16, 193.04)
text("3. PLL CD4046  (PC2 + VCO + loop filter)", 139.7, 81.28, 1.8, True)
part("4xxx:4046", "U1", "CD4046BE", 182.88, 115.57, 0, FP_DIP,
     {"14": "SIGIN", "3": "DIV", "4": "FOUT", "5": "GND", "6": "C1A", "7": "C1B", "8": "GND",
      "9": "VCOIN", "11": "R1N", "12": "R2N", "13": "PC2OUT", "16": "+5V",
      "1": None, "2": None, "10": None, "15": None},
     refpos=(185.42, 95.25, "left bottom"), valpos=(185.42, 139.7, "left top"))
vR("R1", "10k", 147.32, 167.64, "R1N", "R1T")
part("Device:R_Potentiometer_Trim", "RV1", "10k", 162.56, 167.64, 0,
     "Potentiometer_THT:Potentiometer_Bourns_3296W_Vertical", {"1": "R1T", "2": "R1T", "3": "GND"},
     refpos=(165.1, 163.83, "left bottom"), valpos=(165.1, 172.72, "left top"))
vR("R2", "470k", 182.88, 167.64, "R2N", "GND")
vC("C1", "4.7nF", 195.58, 167.64, "C1A", "C1B", FP_CF)
vR("R3", "56k", 213.36, 167.64, "PC2OUT", "VCOIN")
vR("R4", "12k", 226.06, 167.64, "VCOIN", "LF")
vC("C2", "1uF", 238.76, 167.64, "LF", "GND", FP_CF1u)
vC("C3", "47nF", 251.46, 167.64, "VCOIN", "GND", FP_CF)
text("VCO: fmin = 1/(R2 C1),  df = 1/(R1+RV1)C1   |   Loop filter: R3, R4, C2 (+C3 peredam ripple)", 139.7, 190.5, 1.27)

# ================================================================== PEMBAGI N CD4017
rect(269.24, 76.2, 403.86, 193.04)
text("4. PEMBAGI N  (CD4017, N = 2..10 via jumper JP2)", 271.78, 81.28, 1.8, True)
part("4xxx:4017", "U2", "CD4017BE", 299.72, 115.57, 0, FP_DIP,
     {"14": "FOUT", "13": "GND", "15": "RST", "3": "DIV", "4": "Q2", "7": "Q3", "10": "Q4", "1": "Q5",
      "5": "Q6", "6": "Q7", "9": "Q8", "11": "Q9", "16": "+5V", "8": "GND", "2": None, "12": None},
     refpos=(302.26, 92.71, "left bottom"), valpos=(302.26, 142.24, "left top"))
part("Connector_Generic:Conn_02x08_Odd_Even", "JP2", "PILIH N (Q2..Q9)", 355.6, 111.76, 0,
     "Connector_PinHeader_2.54mm:PinHeader_2x08_P2.54mm_Vertical",
     {"1": "Q2", "3": "Q3", "5": "Q4", "7": "Q5", "9": "Q6", "11": "Q7", "13": "Q8", "15": "Q9",
      "2": "RST", "4": "RST", "6": "RST", "8": "RST", "10": "RST", "12": "RST", "14": "RST", "16": "RST"},
     refpos=(353.06, 100.33, "left bottom"), valpos=(345.44, 125.73, "left top"))
vR("R7", "100k", 309.88, 167.64, "RST", "GND")
vR("R9", "330", 325.12, 167.64, "FOUT", "FOUT_OUT")
part("Connector_Generic:Conn_01x05", "J3", "OUTPUT / TITIK UJI", 365.76, 167.64, 0,
     "Connector_PinHeader_2.54mm:PinHeader_1x05_P2.54mm_Vertical",
     {"1": "FOUT_OUT", "2": "DIV", "3": "SIGIN", "4": "VCOIN", "5": "GND"},
     refpos=(368.3, 153.67, "left bottom"), valpos=(368.3, 168.91, "left top"))
text("J3: 1=FOUT  2=DIV (fout/N)  3=REF  4=VCOIN  5=GND", 337.82, 190.5, 1.27)

# ================================================================== CATATAN
rect(15.24, 198.12, 264.16, 243.84)
text("CATATAN", 17.78, 203.2, 1.8, True)
notes = [
 "fout = N x fref = N x 1024 Hz.  Pasang SATU jumper di JP2 pada baris Qn -> N = n (2..9).  Tanpa jumper -> N = 10 (RST ditarik ke GND oleh R7).",
 "JP1: jumper 1-2 = referensi kristal internal (1024 Hz);  2-3 = referensi eksternal dari J2 (sinyal kotak 0-5 V, mis. dari function generator).",
 "Rentang VCO (VDD = 5 V): fmin = 1/(R2*C1) ~ 450 Hz, fmax ~ fmin + 1/((R1+RV1)*C1).  Atur RV1 sehingga N = 10 (10240 Hz) masih terkunci.",
 "Hasil simulasi LTspice (model perilaku): N = 2..10 terkunci tepat di 2048 ... 10240 Hz, waktu lock < 0,11 s.",
 "C1, C2, C3 sebaiknya kapasitor film/milar (polyester); RV1 = trimpot multiturn 3296W 10k.  Semua IC CMOS seri 4000 (CD4046BE, CD4017BE, CD4060BE) + L7805, kemasan DIP/TO-220 -- gunakan soket IC 16 pin.",
]
for i, n in enumerate(notes):
    text(n, 17.78, 210.82 + i*6.35, 1.27)

# ------------------------------------------------------------------ write
libs = "\n".join(dump(e) for (e, p) in LIBS.values())
doc = f'''(kicad_sch (version 20250114) (generator "eeschema") (generator_version "9.0")
(uuid "{ROOT}")
(paper "A3")
(title_block (title "Frequency Synthesizer PLL CD4046 + CD4017") (date "2026-12-11") (rev "1")
 (company "PSEA - Kelompok 3") (comment 1 "fout = N x 1024 Hz, N = 2..10") (comment 2 "Referensi kristal 32.768 kHz / CD4060"))
(lib_symbols
{libs}
)
{chr(10).join(OUT)}
(sheet_instances (path "/" (page "1")))
(embedded_fonts no)
)
'''
open(os.path.join(D, PROJ + ".kicad_sch"), "w", encoding="utf-8", newline="\n").write(doc)
pro = json.load(open("C:/Program Files/KiCad/10.0/share/kicad/template/kicad.kicad_pro"))
pro["meta"]["filename"] = PROJ + ".kicad_pro"
json.dump(pro, open(os.path.join(D, PROJ + ".kicad_pro"), "w"), indent=2)
print("ok, items:", len(OUT), "libs:", len(LIBS))
