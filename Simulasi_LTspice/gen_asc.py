# Generator simbol (.asy) dan schematic (.asc) LTspice untuk PLL kelompok 3.
# Semua teks ASCII murni (aman untuk encoding Windows-1252 LTspice).
import os
D = os.path.dirname(os.path.abspath(__file__))

def sym(name, rect, pins, desc):
    x1, y1, x2, y2 = rect
    L = ["Version 4", "SymbolType CELL",
         f"RECTANGLE Normal {x1} {y1} {x2} {y2}",
         f"WINDOW 0 {x1} {y1-16} Left 2",
         f"WINDOW 3 {x2} {y1-16} Right 2",
         "SYMATTR Prefix X", f"SYMATTR Value {name}",
         f"SYMATTR Description {desc}"]
    for (px, py, just, pname, order) in pins:
        L += [f"PIN {px} {py} {just} 8", f"PINATTR PinName {pname}",
              f"PINATTR SpiceOrder {order}"]
    open(os.path.join(D, name + ".asy"), "w", encoding="ascii", newline="\r\n").write("\n".join(L) + "\n")

# ---- CD4046 : origin di tengah, kotak -112..112 x -176..176
P46 = [(-112,-144,"LEFT","SIGIN(14)",14), (-112,-112,"LEFT","COMPIN(3)",3),
       (-112,-64,"LEFT","VCOIN(9)",9), (-112,-16,"LEFT","R1(11)",11),
       (-112,16,"LEFT","R2(12)",12), (-112,64,"LEFT","C1A(6)",6),
       (-112,96,"LEFT","C1B(7)",7),
       (112,-144,"RIGHT","PC2OUT(13)",13), (112,-112,"RIGHT","PC1OUT(2)",2),
       (112,-80,"RIGHT","PCP(1)",1), (112,-16,"RIGHT","VCOOUT(4)",4),
       (112,48,"RIGHT","SFOUT(10)",10), (112,96,"RIGHT","ZENER(15)",15),
       (0,-176,"TOP","VDD(16)",16), (0,176,"BOTTOM","VSS(8)",8),
       (-64,176,"BOTTOM","INH(5)",5)]
sym("CD4046", (-112,-176,112,176), P46, "CMOS PLL CD4046B (model perilaku, pll_models.lib)")

# ---- CD4017 : kotak -112..112 x -176..208
P17 = [(-112,-144,"LEFT","CLK(14)",14), (-112,-48,"LEFT","RST(15)",15),
       (112,-144,"RIGHT","Q0(3)",3), (112,-112,"RIGHT","Q1(2)",2),
       (112,-80,"RIGHT","Q2(4)",4), (112,-48,"RIGHT","Q3(7)",7),
       (112,-16,"RIGHT","Q4(10)",10), (112,16,"RIGHT","Q5(1)",1),
       (112,48,"RIGHT","Q6(5)",5), (112,80,"RIGHT","Q7(6)",6),
       (112,112,"RIGHT","Q8(9)",9), (112,144,"RIGHT","Q9(11)",11),
       (112,176,"RIGHT","CO(12)",12),
       (0,-176,"TOP","VDD(16)",16), (0,208,"BOTTOM","VSS(8)",8),
       (-64,208,"BOTTOM","CINH(13)",13)]
sym("CD4017", (-112,-176,112,208), P17, "CMOS decade counter CD4017B (model perilaku, pll_models.lib)")

W = []   # wires
F = []   # flags
S = []   # symbols
T = []   # texts

def wire(x1, y1, x2, y2): W.append(f"WIRE {x1} {y1} {x2} {y2}")
def flag(x, y, n): F.append(f"FLAG {x} {y} {n}")

def stub(px, py, d, name, L=48):
    dx, dy = {"l": (-L, 0), "r": (L, 0), "u": (0, -L), "d": (0, L)}[d]
    wire(px, py, px+dx, py+dy)
    if name is not None:
        flag(px+dx, py+dy, name)

def ic(name, x, y, inst, pins, nets):
    S.append(f"SYMBOL {name} {x} {y} R0\nSYMATTR InstName {inst}")
    for (px, py, just, pname, order) in pins:
        net = nets.get(order)
        if net is None:
            continue
        d = {"LEFT": "l", "RIGHT": "r", "TOP": "u", "BOTTOM": "d"}[just]
        stub(x+px, y+py, d, net)

# ---------- U1 CD4046 ----------
ic("CD4046", 640, 560, "U1", P46,
   {14: "REF", 3: "DIV", 9: "VCOIN", 11: "R1N", 12: "R2N", 6: "C1A", 7: "C1B",
    13: "PC2OUT", 2: "PC1OUT", 1: "PCP", 4: "VCO", 16: "VDD", 8: "0", 5: "0"})
# ---------- U2 CD4017 ----------
ic("CD4017", 1600, 560, "U2", P17,
   {14: "VCO", 15: "RSTN", 3: "DIV", 2: "Q1", 4: "Q2", 7: "Q3", 10: "Q4", 1: "Q5",
    5: "Q6", 6: "Q7", 9: "Q8", 11: "Q9", 12: "CO", 16: "VDD", 8: "0", 13: "0"})

def res(inst, val, x, y, top, bot):
    S.append(f"SYMBOL res {x} {y} R0\nSYMATTR InstName {inst}\nSYMATTR Value {val}")
    stub(x+16, y+16, "u", top); stub(x+16, y+96, "d", bot)

def cap(inst, val, x, y, top, bot):
    S.append(f"SYMBOL cap {x} {y} R0\nSYMATTR InstName {inst}\nSYMATTR Value {val}")
    stub(x+16, y, "u", top); stub(x+16, y+64, "d", bot)

def vsrc(inst, val, x, y, top, bot):
    S.append(f"SYMBOL voltage {x} {y} R0\nWINDOW 123 0 0 Left 0\nWINDOW 39 0 0 Left 0\n"
             f"SYMATTR InstName {inst}\nSYMATTR Value {val}")
    stub(x, y+16, "u", top); stub(x, y+96, "d", bot)

# ---------- sumber (atas) ----------
vsrc("V1", "5", 128, 64, "VDD", "0")
vsrc("VREF", "PULSE(0 5 0 100n 100n {0.5/fref} {1/fref})", 336, 64, "REF", "0")

# ---------- komponen VCO (bawah U1) ----------
res("R1", "15k", 400, 960, "R1N", "0")
res("R2", "470k", 560, 960, "R2N", "0")
cap("C1", "4.7n", 720, 976, "C1A", "C1B")

# ---------- loop filter (antara U1 dan U2), di-wire langsung ----------
# R3 horizontal (R90): pin A=(sx-16,sy+16) kanan, B=(sx-96,sy+16) kiri
S.append("SYMBOL res 1104 288 R90\nWINDOW 0 0 56 VBottom 2\nWINDOW 3 32 56 VTop 2\n"
         "SYMATTR InstName R3\nSYMATTR Value 56k")
wire(1008, 304, 960, 304); flag(960, 304, "PC2OUT")
wire(1088, 304, 1184, 304); flag(1184, 304, "VCOIN")
S.append("SYMBOL res 1168 352 R0\nSYMATTR InstName R4\nSYMATTR Value 12k")
wire(1184, 304, 1184, 368)
S.append("SYMBOL cap 1168 496 R0\nSYMATTR InstName C2\nSYMATTR Value 1u")
wire(1184, 448, 1184, 496)
wire(1184, 560, 1184, 608); flag(1184, 608, "0")
# C3 anti-ripple, paralel dari VCOIN ke GND
wire(1184, 304, 1280, 304)
S.append("SYMBOL cap 1264 368 R0\nSYMATTR InstName C3\nSYMATTR Value 47n")
wire(1280, 304, 1280, 368)
wire(1280, 432, 1280, 480); flag(1280, 480, "0")

# ---------- pull-down RESET ----------
res("RPD", "100k", 1440, 960, "RSTN", "0")

# ---------- teks ----------
y = 1216
def txt(s, dy=32, x=96):
    global y
    T.append(f"TEXT {x} {y} Left 2 {s}"); y += dy

txt(";KELOMPOK 3 PSEA - Frequency Synthesizer PLL CD4046 + pembagi N CD4017   (fout = N x fref)")
txt(";Referensi 1024 Hz = keluaran Q5 CD4060 + kristal 32.768 kHz (pada simulasi diganti sumber pulsa ideal VREF)")
txt(";R1 = 15k mewakili R1 10k + trimpot RV1 10k (diset 5k) pada PCB.  C3 47n meredam ripple VCOIN")
txt(";Jumper JP2 (Q2..Q9 -> RESET 4017) dimodelkan dengan BSEL di bawah: N berubah dari N1 ke N2 pada t = Tsw")
y += 16
txt("!.include pll_models.lib")
txt("!.param fref=1024 N1=4 N2=8 Tsw=0.25")
txt("!.tran 0 0.5 0 2u uic")
txt("!BNS NSEL 0 V=if(time<Tsw,N1,N2)")
txt("!BSEL RSEL 0 V=if(abs(V(NSEL)-2)<0.5,V(Q2),if(abs(V(NSEL)-3)<0.5,V(Q3),if(abs(V(NSEL)-4)<0.5,V(Q4),if(abs(V(NSEL)-5)<0.5,V(Q5),if(abs(V(NSEL)-6)<0.5,V(Q6),if(abs(V(NSEL)-7)<0.5,V(Q7),if(abs(V(NSEL)-8)<0.5,V(Q8),if(abs(V(NSEL)-9)<0.5,V(Q9),0))))))))")
txt("!RJP1 RSEL RSTN 1")
txt("!.meas tran tA FIND time WHEN V(VCO)=2.5 RISE=1 TD=0.225")
txt("!.meas tran tB FIND time WHEN V(VCO)=2.5 RISE=101 TD=0.225")
txt("!.meas tran fout1 PARAM 100/(tB-tA)")
txt("!.meas tran tC FIND time WHEN V(VCO)=2.5 RISE=1 TD=0.48")
txt("!.meas tran tD FIND time WHEN V(VCO)=2.5 RISE=101 TD=0.48")
txt("!.meas tran fout2 PARAM 100/(tD-tC)")
txt("!.meas tran vc1 AVG V(VCOIN) FROM 0.23 TO 0.25")
txt("!.meas tran vc2 AVG V(VCOIN) FROM 0.48 TO 0.499")

out = ["Version 4.1", f"SHEET 1 2000 {y+64}"] + W + F + S + T
open(os.path.join(D, "PLL_CD4046_Kelompok3.asc"), "w", encoding="ascii", newline="\r\n").write("\n".join(out) + "\n")
print("ok", len(W), "wires", len(F), "flags")
