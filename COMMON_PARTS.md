# GEN7_ELEC Commonly Used Parts & Design Standards

This document consolidates proven part selections, KiCad footprints, and lessons learned from `GEN6_ELEC` together with `GEN7_ELEC` architecture updates. Agents and engineers designing boards in `GEN7_ELEC` should read this file before selecting parts, editing schematics, or updating footprints.

> **Important Library Note:** Most `GEN6_ELEC` boards (and `AMS slave LTC` in `GEN7_ELEC`) reference external global KiCad libraries (`RMC_Resistor`, `RMC_Capacitor`, `RMC_LED`, `RMC_SO`, `RMC_SOT`, `RMC_QFP`, `RMC_Crystal`, `RMC_Connnector` *[sic — triple `n`]*). New custom symbols/footprints added in `GEN7_ELEC` should live in project-local `${KIPRJMOD}/lib/` directories registered in `sym-lib-table` and `fp-lib-table` (version 7) so projects remain self-contained.

---

## 1. Standard Passives & Discrete Parts (GEN6 Baseline)

| Category | Standard Values / Parts | Standard Footprint | Notes |
| :--- | :--- | :--- | :--- |
| **Resistors** | `1k`, `4.7k`, `10k`, `100k`, `10M`, `120R`, `100R`, `51R` | `RMC_Resistor:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder_L` | Default hand-solderable 0805 across GEN6 & GEN7. Use `2512` (`R_2512_6332Metric_Pad1.40x3.35mm_HandSolder`) for high-dissipation shunts/bleeders. |
| **Capacitors** | `100nF`, `1uF`, `10uF`, `22uF`, `12pF`, `22pF`, `10nF`, `100pF` | `RMC_Capacitor:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder_L` | Use `1210` for `47uF` bulk input caps (e.g., TPS54302 `VIN`). |
| **LEDs** | Indicator LEDs (with `1k` series resistor on 5V) | `RMC_LED:LED_0805_2012Metric_Pad1.45x1.40mm_HandSolder` | Used on BDUCU, VCU, Dash, Slaves, TSAL. |
| **Transistors** | `AO3400A` (NMOS 30V/5.7A), `AO3401A` (PMOS), `MMBT3906` (PNP), `MMBT3904` (NPN) | `RMC_SOT:SOT-23` / `Package_TO_SOT_SMD:SOT-23` | General signal/small-load switching. Do **not** drive inductive contactor coils directly without a dedicated driver or flyback clamping. |
| **Protection** | `SMF16CA` (bidirectional TVS), `BZT52B5V1` (5.1V Zener), `1N4148W` | `Diode_SMD:D_SOD-123F` | Standard 12V input TVS and 5V ADC clamp. |
| **Fuses** | Littelfuse 462 (`0461.500ER`) for HV sense taps; `Fuse_1210` for +5V rail | `${KIPRJMOD}/lib/fuse` (`LittleFuse_462`), `Fuse_1210_3225Metric_Pad1.42x2.65mm_HandSolder` | Keep HV sense fuse directly adjacent to HV+ connector. |

---

## 2. Standard ICs & Active Subsystems (GEN6 Baseline)

| Subsystem | Part Number / Value | Symbol / Footprint | Notes |
| :--- | :--- | :--- | :--- |
| **MCU** | `ATmega328-A` / `ATmega328P-A` | `MCU_Microchip_ATmega:ATmega328-A` / `RMC_QFP:TQFP-32_7x7mm_P0.8mm_L` | Used across BDUCU, VCU, Dash, GEN6 slaves. Clocked with `16MHz` crystal (`Y`, `22pF` load caps, `10M` parallel). ISP: `PinHeader_2x03_P2.54mm_Vertical`. |
| **CAN Controller** | `MCP2515-xST` | `Interface_CAN_LIN:MCP2515-xST` / `RMC_SO:TSSOP-20_4.4x6.5mm_P0.65mm` | Clocked with `20MHz` crystal (`12pF` load caps, `10M` parallel). `10k` pull-ups on `~CS`, `~INT`, `~RESET`. |
| **CAN Transceiver** | `TJA1050T_CM_118` (non-iso), `TJA1051T`, `ISO1050DUB` (iso) | `RMC_SO:SOIC-8_3.9x4.9mm_P1.27mm_RMC_Handsolder` | `120R` termination across CAN_H/CAN_L when node is at bus end; `S` pin to `GND`. |
| **12V→5V Buck** | `TPS54302` | `Regulator_Switching:TPS54302` / `RMC_SOT:SOT-23-6_Handsoldering_Extended_RMC` | With `10uH` inductor (`L_6.3x6.3_H3`), `47uF` in, `2×22uF` out, `100k`/`13k3` FB divider (`V_out ≈ 5.08V`). |
| **Iso 5V-5V DC/DC** | `B0505MT-1WR4` | `${KIPRJMOD}/lib/B0505/` | Isolated supplies for `AC-` and `TS-` analog sensing domains. |
| **Linear Optocoupler** | `LOC110` | `${KIPRJMOD}/lib/LOC110/` (`LOC110P`) | HV-to-LV isolated analog feedback (pair with `SGM722` on HV side, `6× 210k` + `10k` HV divider = `1/127`). |
| **Op-Amp (ADC Buffer)** | **`SGM722`** (preferred RRIO) | `SOIC-8_3.9x4.9mm_P1.27mm_RMC_Handsolder` | **Use `SGM722`, NOT `LM358`, for 0–5V single-supply buffering.** `LM358` clips at ~3.5V on a 5V rail. |
| **Digital Input Conditioning** | `40106` (Schmitt inverter) + `LTV-847S` (quad opto) | `SOIC-14`, `SOIC-16` | Pair with `SMF16CA` TVS, `10k` PU/PD, `1k`/`100nF` RC filter, and **mandatory `4.7k` emitter pull-downs** on `LTV-847S` outputs. |
| **Crystals** | `16MHz` (MCU), `20MHz` (MCP2515), `8MHz` | `RMC_Crystal:Crystal_HC49-U_Vertical_W_SMD` | Standard crystal package across GEN6. |

---

## 3. GEN7 Architecture Additions & Standards

### 3.1 BMS isoSPI Architecture (Replaces GEN6 BQ76940 + ATmega328 + MCP2515 Slaves)
- **Slave Monitor IC:** `LTC6812-1` (15-cell, configured for 14S in `AMS slave LTC`), `LQFP64_DC3036A_ADI`.
- **Master isoSPI Transceiver:** `LTC6820` (`LTC6820IMS` 16-lead MSOP, `Package_SO:MSOP-16_3x4.039mm_P0.5mm`).
  - Operating mode on BDUCU7: `MSTR=+5V`, `EN=+5V` (keep awake, or wire to MCU if low-power sleep desired), `SLOW=GND` (>200kHz), `POL=+5V` & `PHA=+5V` (SPI Mode 3, matching LTC6812).
  - **Bias resistor divider:** `RB1 = 1.2kΩ` (`IBIAS` → `ICMP`), `RB2 = 820Ω` (`ICMP` → `GND`) → `IB ≈ 0.99 mA`, `IDRV ≈ 19.8 mA`, `VICMP ≈ 0.81 V`, `VTCMP ≈ 0.405 V`.
  - **Open-drain MISO caveat:** When `MSTR = 1`, `MISO` is **open-drain** and requires an external pull-up to `VDDS` (`≤ 2kΩ` recommended by datasheet Note 8 for `tRISE < 110ns` at `SLOW=0`). Use **`1kΩ`** on BDUCU7.
  - Limit capacitance on `IBIAS` pin to `< 50pF`.
- **Isolation Transformer (with integrated CMC):** Bourns **`SM91501ALE`** (1600V, AEC-Q200, 12-pin SOP; Mouser `652-SM91501ALE`), stored locally in `${KIPRJMOD}/lib/SM91501/`.
  - Split termination on IC side (matching `AMS slave LTC`): two `51Ω` resistors in series (102Ω differential), each bypassed with `100pF`, center midpoint to `GND` via `10nF`; transformer IC-side center tap (`C_TX`/`C_RX`) to `GND` via `10nF`.
  - Note: `AMS slave LTC` has a schematic text note saying `SM91502AL-E`, but the placed symbol, footprint, and 3D model are `SM91501ALE`.
- **isoSPI Connector:**
  - Slave board (`AMS slave LTC`): vertical Molex Micro-Fit 3.0 1×2 (`43650-0224`).
  - BDUCU7: horizontal Molex Micro-Fit 3.0 1×2 (`Connector_Molex:Molex_Micro-Fit_3.0_43650-0200_1x02_P3.00mm_Horizontal`), `Pin 1 = ISOSPI_IP`, `Pin 2 = ISOSPI_IM`.

### 3.2 Contactor / Relay Low-Side Driver (GEN7)
- **GEN7 100A Contactor:** **DELIXI `CDEV6i-100A`** (12V DC coil option, **6W continuous** pull-in and hold = **0.50 A @ 12V**, **no internal economizer**, **non-polarized coil — no internal flyback diode**).
- **Dedicated Quad Low-Side Driver:** TI **`DRV8803PWPR`** (`Package_SO:HTSSOP-16-1EP_4.4x5mm_P0.65mm_EP3.4x5mm_Mask2.66x2.46mm_ThermalVias`).
  - 4-channel low-side DMOS driver, 8.2–60V `VM`, 1A continuous / 2A peak per channel, **integrated inductive clamp diodes** (via `VCLAMP` tied to `+12V`), overcurrent & thermal shutdown, open-drain `~FAULT` output.
  - **Polarity change vs BDUCU6:** `DRV8803` inputs `IN1`–`IN4` are **active-HIGH** (BDUCU6's PNP+NMOS stage was active-LOW). Firmware must invert `PD0`, `PD1`, `PD4`, `PD5` logic!
  - `PowerPAD` (pin 17) **must** be tied to `GND` with thermal vias.

### 3.3 Connectors
| Signal / Domain | Standard Connector | KiCad Footprint | Notes |
| :--- | :--- | :--- | :--- |
| **HV Measurement Taps (`TS+`, `TS-`, `AC+`, `AC-`)** | Horizontal Molex Mini-Fit Jr 2-pin (`5569-02A2`, 4.20 mm pitch) | `Connector_Molex:Molex_Mini-Fit_Jr_5569-02A2_2x01_P4.20mm_Horizontal` | GEN7 upgrade from GEN6 Micro-Fit 3.0 `43650-0200`. Keep separate 2-pin housings for HV+/HV− creepage isolation; both pins of each plug are shorted to the single HV net. |
| **LV Power / Signals / CAN0 / AIR** | Horizontal Molex Micro-Fit 3.0 2-row (`43045-0200/0400/0600/0800`) | `RMC_Connnector:Molex_Micro-Fit_3.0_43045-*_Horizontal_BiggerPad` | Carried over from GEN6 for harness compatibility (`J6` AIR, `J7` +12V, `J10` control+CAN0, `J12` Hall, `J13` thermistors). |
| **isoSPI Port (BDUCU7)** | Horizontal Molex Micro-Fit 3.0 1×2 (`43650-0200`) | `Connector_Molex:Molex_Micro-Fit_3.0_43650-0200_1x02_P3.00mm_Horizontal` | `Pin 1 = ISOSPI_IP`, `Pin 2 = ISOSPI_IM`. |

---

## 4. Lessons Learned & Known Gotchas from GEN6 (`BDUCU6`)

1. **`LM358` clips on 0–5V rails:** `BDUCU6` used `LM358` for `U8` (Hall current buffer) and `U9` (thermistor buffer), which saturates around ~3.5V when powered from `+5V`. Always use **`SGM722`** (rail-to-rail I/O) for 5V single-supply ADC buffers.
2. **Missing optocoupler emitter pull-downs:** In `BDUCU6` `4_input.kicad_sch`, `R64`–`R67` (`4.7k` from `U16` `LTV-847S` emitters to `GND`) were omitted from the PCB, leaving inputs floating when optos turn off. Always include them.
3. **Inductive flyback protection:** `BDUCU6` had no flyback diodes on its discrete `AO3400A` low-side outputs. Non-polarized contactors like `DELIXI CDEV6i-100A` have no internal coil clamp. Using `DRV8803` with `VCLAMP` tied to `+12V` provides built-in clamping.
4. **Inverter polarity in `4_input.kicad_sch`:** `U15` (`40106`) inverts the 12V digital input polarity relative to the stale `BDUCU6` `pins.h`. Always verify pin definitions against the active `.kicad_sch`, not stale firmware headers or old CSV BOMs (`BDUCU.csv` in GEN6 was stale).
5. **Stale BOMs & missing LCSC fields:** Neither `GEN6_ELEC` nor `GEN7_ELEC` populates LCSC part numbers consistently in schematics. When ordering PCBs, verify MPNs against active schematic properties and datasheets.
6. **External `RMC_*` libraries:** Footprints prefixed `RMC_*` are installed globally on team workstations, not committed in the repo. `kicad-cli` may warn about missing `RMC_*` footprint libraries on headless machines without those global tables.
