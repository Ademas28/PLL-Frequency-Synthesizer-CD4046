# Kelompok 3 PSEA: Frequency Synthesizer dengan PLL (CD4046)

**Prinsip:** f_out = N × f_ref = N × 1024 Hz, dengan N = 2..10 dipilih lewat jumper.

```
Kristal 32.768 kHz ──► CD4060 (÷32) ──► 1024 Hz ──► PC2 CD4046 ──► Loop filter ──► VCO CD4046 ──► f_out
                                                        ▲                                       │
                                                        └──── Q0 CD4017 (÷N, jumper Qn→RESET) ◄──┘
```

## Isi folder

| Folder/file | Isi |
|---|---|
| `Simulasi_LTspice/PLL_CD4046_Kelompok3.asc` | Schematic LTspice utama (N berubah 4 → 8 pada t = 250 ms) |
| `Simulasi_LTspice/PLL_sweepN.cir` | Sweep N = 2..10 (tabel hasil) |
| `Simulasi_LTspice/pll_models.lib` | Model perilaku CD4046 & CD4017 (urutan pin = pin IC asli) |
| `Simulasi_LTspice/CD4046.asy`, `CD4017.asy` | Simbol LTspice (nomor pin ditampilkan) |
| `Simulasi_LTspice/grafik/` | Grafik hasil simulasi + `tabel_hasil_sweepN.csv` |
| `KiCad_PLL/PLL_Kelompok3.kicad_pro/.kicad_sch` | Schematic KiCad 10 lengkap (footprint sudah diisi, ERC 0 error) |
| `KiCad_PLL/PLL_Kelompok3.pdf` | Export PDF schematic |
| `KiCad_PLL/PLL_Kelompok3.kicad_pcb` | PCB: footprint sudah terpasang, routing dikerjakan manual |
| `*.py` | Script generator (tidak wajib dibuka) |

## Perhitungan desain (VDD = 5 V)

* VCO CD4046: f_min = 1/(R2·C1) = 1/(470k·4.7n) ≈ 450 Hz; Δf = 1/(R1·C1) = 1/(15k·4.7n) ≈ 14,1 kHz
  → K_vco ≈ 14,1 kHz / 5 V = 2,82 kHz/V (2π·2820 = 17 720 rad/s/V)
* PC2: K_d = VDD/4π = 0,398 V/rad
* Loop filter (PC2 tri-state): τ1 = R3·C2 = 56k·1µ = 56 ms, τ2 = R4·C2 = 12k·1µ = 12 ms
  ω_n = √(K_d·K_vco / (N·τ1)), ζ = ω_n·τ2/2 → N = 10: ω_n ≈ 112 rad/s, ζ ≈ 0,67; N = 2: ζ ≈ 1,5
* C3 = 47 nF meredam spike PC2 di VCOIN (ripple turun dari 0,44 Vp-p menjadi < 0,1 mVp-p)

## Hasil simulasi LTspice

| N | Target (Hz) | Simulasi (Hz) | V_VCOIN (V) | t_lock (ms) |
|---|---|---|---|---|
| 2 | 2048 | 2048,000 | 0,567 | 1,4 |
| 3 | 3072 | 3072,000 | 0,931 | 2,8 |
| 4 | 4096 | 4096,000 | 1,294 | 13,5 |
| 5 | 5120 | 5120,000 | 1,658 | 22,2 |
| 6 | 6144 | 6144,000 | 2,021 | 35,7 |
| 7 | 7168 | 7168,000 | 2,385 | 45,5 |
| 8 | 8192 | 8191,999 | 2,748 | 60,2 |
| 9 | 9216 | 9216,000 | 3,112 | 79,8 |
| 10 | 10240 | 10240,001 | 3,476 | 101,2 |

## Daftar komponen (semua tersedia umum di toko elektronik / marketplace Indonesia)

| Ref | Komponen | Jumlah |
|---|---|---|
| U1 | CD4046BE (atau HEF4046BP), DIP-16 | 1 |
| U2 | CD4017BE, DIP-16 | 1 |
| U3 | CD4060BE, DIP-16 | 1 |
| U4 | L7805CV (TO-220) | 1 |
| X1 | Kristal 32.768 kHz (tabung 2×6 mm, kristal jam) | 1 |
| D1 | 1N4007 | 1 |
| D2 | LED 3 mm | 1 |
| R1 | 10k | 1 |
| RV1 | Trimpot multiturn 3296W 10k | 1 |
| R2 | 470k | 1 |
| R3 | 56k | 1 |
| R4 | 12k | 1 |
| R5 | 10M | 1 |
| R6 | 330k | 1 |
| R7 | 100k | 1 |
| R8, R10 | 1k | 2 |
| R9 | 330Ω | 1 |
| C1 | 4,7 nF film/milar (472) | 1 |
| C2 | 1 µF film/milar (105), non-polar | 1 |
| C3 | 47 nF film/milar (473) | 1 |
| C4, C5 | 22 pF keramik | 2 |
| C7, C8, C10–C12 | 100 nF keramik (104) | 5 |
| C6 | 100 µF/25 V elco (diameter ≤ 6,3 mm, pitch 2,5 mm) | 1 |
| C9 | 10 µF/16 V elco (diameter 5 mm, pitch 2 mm) | 1 |
| J1 | DC jack 2,1 mm (PCB) | 1 |
| JP1 | Pin header 1×3 + jumper | 1 |
| JP2 | Pin header 2×8 + jumper | 1 |
| J2 / J3 | Pin header 1×2 / 1×5 | 1 / 1 |
| – | Soket IC 16 pin | 3 |

## PCB

Semua simbol di schematic sudah punya footprint THT; PCB dirute manual di KiCad.
Footprint dibuat ringkas: resistor berdiri (pitch 2,54 mm), keramik disk 2,5 mm, film 5 mm, dioda berdiri,
elco C6 Ø6,3 mm/2,5 mm dan C9 Ø5 mm/2 mm.

## Catatan

* Model LTspice CD4046/CD4017 adalah **model perilaku** yang disusun dari persamaan datasheet,
  bukan model pabrikan. VCO IC asli bisa meleset ±20–30 %, jadi atur RV1 sampai N = 10 (10 240 Hz) masih terkunci
  (ukur VCOIN di J3 pin 4: untuk semua N nilainya harus berada di antara sekitar 0,5 V dan 4,5 V).
* Jangan memakai 74HC4046 sebagai pengganti: rumus VCO-nya berbeda.
* Pada simulasi, osilator kristal diganti sumber pulsa ideal 1024 Hz, karena simulasi kristal 32 kHz yang ber-Q tinggi butuh waktu sangat lama.
