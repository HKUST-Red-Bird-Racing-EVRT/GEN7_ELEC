# BDUCU7 (GEN7 Battery Disconnect Unit Control Unit)

`BDUCU7` is the GEN7 evolution of `GEN6_ELEC/BDUCU`, updated for the **`LTC6812-1` isoSPI** accumulator slave architecture (`AMS slave LTC`), **TI `DRV8803PWPR`** quad low-side contactor driver for **`DELIXI CDEV6i-100A`** contactors, and horizontal **Molex Mini-Fit Jr `5569-02A2`** HV measurement connectors.

> Read [`../COMMON_PARTS.md`](../COMMON_PARTS.md) before modifying parts or libraries.

---

## Architecture Changes (BDUCU6 → BDUCU7)

| Area | BDUCU6 (GEN6) | BDUCU7 (GEN7) | Notes |
| :--- | :--- | :--- | :--- |
| **Slave BMS Bus** | `CAN1` (`U13` `MCP2515` + `U14` `TJA1050` + `Y3` `20MHz`) on `J11` (`43045-0400` 2×2) | Single **`LTC6820`** (`U13`, MSOP-16) + Bourns **`SM91501ALE`** (`U18`, Port B) on `J11` (horizontal Micro-Fit 3.0 1×2 **`43650-0200`**) | Matches `GEN7_ELEC/AMS slave LTC`. Split termination: `51Ω` + `100pF` ×2 + `10nF` mid-to-GND; `C_TX` to GND via `10nF`. Bias: `R49=1.2k`, `R50=820Ω` (`IB ≈ 0.99mA`, `IDRV ≈ 19.8mA`, `VTCMP ≈ 0.405V`). `R47=1k` pull-up on open-drain `MISO`. |
| **Vehicle CAN Bus** | `CAN0` (`U10` `MCP2515` + `U11` `TJA1050`) on `J10` | Unchanged | Single remaining `MCP2515` channel. |
| **Low-Side Relay Outputs (`AIR-`, `AIR+`, `PRE`, `AMS_ERR_12`)** | 4× discrete `MMBT3906` + `AO3400A` (`power_mos.kicad_sch`, no flyback clamp) | Single **TI `DRV8803PWPR`** (`U19`, HTSSOP-16-1EP) | Rated for 1A cont / 2A peak per channel with integrated inductive clamp diodes (`VCLAMP` tied to `+12V`). Sized for **DELIXI `CDEV6i-100A`** 12V coils (6W cont = **0.50A @ 12V**, no internal economizer, non-polarized / no internal flyback diode). |
| **HV Measurement Plugs (`J1`–`J4`)** | Horizontal Micro-Fit 3.0 1×2 (`43650-0200`, 3.00mm pitch) | Horizontal **Mini-Fit Jr 2-pin (`5569-02A2`, 4.20mm pitch)** | Applied to all 4 plugs (`J1` `TS+`, `J2` `TS-`, `J3` `AC+`, `J4` `AC-`). Both pins of each plug remain shorted to its single HV net for creepage isolation between `+`/`−`. |
| **Analog Buffers (`U8`, `U9`)** | `LM358` (clips at ~3.5V on 5V rail) | **`SGM722`** (rail-to-rail I/O) | Fixes GEN6 Hall/thermistor ADC clipping bug. |
| **Optocoupler Pull-Downs (`R64`–`R67`)** | Present in `4_input.kicad_sch`, **missing on PCB** | `4.7k` 0805 pull-downs placed on `B.Cu` beside `U16` (`LTV-847S`) | Prevents floating `SDC_5`, `INPUT2_5V`, `TS_ACT_5`, `RST` inputs when optocouplers turn off. |
| **Power Flags** | Missing (7 `power_pin_not_driven` ERC errors) | `PWR_FLAG` added for `+12V`, `+5V`, `GND`, `+5VP`, `GND1`, `+5VL`, `GND2` | Full schematic passes `kicad-cli sch erc --severity-all` with **0 errors**. |

---

## Firmware Breaking Changes (vs BDUCU6)

> **CRITICAL:** Do **not** flash unmodified BDUCU6 firmware onto BDUCU7.

1. **Relay Output Polarity Inverted (`PD0`, `PD1`, `PD4`, `PD5`):**
   - BDUCU6 (`MMBT3906` + `AO3400A`) was **active-LOW** (logic `0` energized coil).
   - BDUCU7 (`DRV8803PWPR` `IN1`–`IN4`) is **active-HIGH** (logic `1` turns on low-side sink / energizes coil).
   - Mapping: `PD1` → `IN1` (`~{AIR-}`), `PD4` → `IN2` (`~{AIR+}`), `PD5` → `IN3` (`~{PRE}`), `PD0` → `IN4` (`AMS_ERR_12`).
   - Status LEDs `D4`–`D7` are driven from the 5V MCU input signals (`ON` when `HIGH` / output commanded ON).
2. **`PD6` (`ATmega328-A` Pin 10):** Reassigned from `CAN1_CS` → **`ISOSPI_CS`** (active-LOW chip select for `LTC6820` / `LTC6812-1` chain).
3. **`PD3` (`ATmega328-A` Pin 1):** Reassigned from `INT_1` → **`DRV_nFAULT`** (active-LOW open-drain fault output from `DRV8803PWPR`, `10k` pull-up `R31` to `+5V`).
4. **SPI Mode 3 for isoSPI:** `LTC6820` is hard-strapped to **`POL=1` (`+5V`), `PHA=1` (`+5V`), `MSTR=1` (`+5V`), `SLOW=0` (`GND`), `EN=1` (`+5V`)** — configure AVR SPI as **Mode 3** (`CPOL=1, CPHA=1`), while keeping `CAN0` (`MCP2515`) compatible (MCP2515 supports Mode 0 and Mode 3).
5. **Note on `4_input` polarity:** `U15` (`40106`) remains in the schematic (same inversion as BDUCU6 hardware — verify against the actual schematic rather than stale GEN6 `pins.h`).

---

## Project-Local Libraries (`lib/`)

- `lib/LTC6820/LTC6820.kicad_sym` — `LTC6820` MSOP-16 symbol (uses built-in `Package_SO:MSOP-16_3x4.039mm_P0.5mm`).
- `lib/DRV8803/DRV8803.kicad_sym` — `DRV8803` HTSSOP-16-1EP symbol (uses built-in `Package_SO:HTSSOP-16-1EP_4.4x5mm_P0.65mm_EP3.4x5mm_Mask2.66x2.46mm_ThermalVias`).
- `lib/SM91501.pretty/` — Bourns `SM91501ALE` symbol, footprint, and STEP model (copied from `GEN7_ELEC/AMS slave LTC/lib/`).
- `lib/LOC110/`, `lib/B0505/`, `lib/fuse/` — carried over from `GEN6_ELEC/BDUCU/lib/`.

---

## Verification Status

- **Schematic ERC (`kicad-cli 10.0.4 sch erc --severity-all`):** **0 errors** (286 warnings — pre-existing BDUCU6 global `RMC_*` library warnings, `endpoint_off_grid`, `lib_symbol_mismatch`, `multiple_net_names` for `AC-`/`GND1` & `TS-`/`GND2`, and `U15` unplaced units `E`/`F`).
- **PCB Sync (`BDUCU7.kicad_pcb`):** **162 footprints, 0 footprint errors, 66 unconnected pads** (expected ratsnest on the newly replaced isoSPI, `DRV8803`, `R64`–`R67`, and Mini-Fit Jr `J1`–`J4` footprints). Ready for manual placement refinement and routing.

---

## Manual PCB Routing Checklist (Before Fabrication)

1. **HV Creepage & Clearance (`J1`–`J4` Mini-Fit Jr `5569-02A2`):**
   - Mini-Fit Jr housings (`22.3 × 6.5 mm`) are significantly larger than Micro-Fit 3.0. Verify board-edge alignment, connector mating clearance, HV+ to HV− creepage/clearance per FSAE EV rules, and remove any conflicting silkscreen/traces under/around `J1`–`J4`.
   - Re-route `J1` (`TS+` → `F1`), `J2` (`TS-`), `J3` (`AC+` → `F2`), `J4` (`AC-`).
2. **isoSPI (`U13` `LTC6820`, `U18` `SM91501ALE`, `J11`):**
   - Refine placement of `U13`, `U18`, and passives (`C29`, `C30`, `C40`–`C43`, `R47`–`R51`, `R71`) in the vacated `CAN1` region to clear all courtyards/copper.
   - Route `IP`/`IM` as a tight differential pair; keep `R47` (`1k`) close to `U13` `MISO`, `C29`/`C30` close to `VDD`/`VDDS`, and keep `IBIAS` trace short (`< 50pF`).
   - Enforce a **copper keepout / isolation barrier** across `U18` (`SM91501ALE`) between LV `GND` and cable-side `ISOSPI_IP`/`ISOSPI_IM`.
   - Route `ISOSPI_IP`/`ISOSPI_IM` cleanly from `U18` pins 12/10 to `J11` pins 1/2 (`43650-0200`).
3. **`DRV8803PWPR` (`U19`) & Status LEDs (`D4`–`D7`):**
   - Refine placement of `U19`, `C44`, `C45`, `R31`–`R35` in the vacated `POWER_MOS` area and verify zero courtyard/track overlaps.
   - Pour solid `GND` copper connected to `U19` `PowerPAD` (pin 17) with thermal vias to the bottom `GND` plane.
   - Keep `C44` (`100nF`) and `C45` (`10uF`) right next to `VM`/`VCLAMP` (pins 1 & 2); use wide traces (`≥ 0.5–1.0 mm`) for the 0.5A contactor outputs `~{AIR-}`, `~{AIR+}`, `~{PRE}` to `J6`.
   - Re-route `D4`–`D7` (`GND` cathode + `R32`–`R35` from `AIR-_5`, `AIR+_5`, `PRE_5`, `AMS_ERR`).
4. **Optocoupler Pull-Downs (`R64`–`R67`):**
   - Finalize placement/routing of `R64`–`R67` (`4.7k`) on `B.Cu` between `U16` emitter outputs (`SDC_5`, `INPUT2_5V`, `TS_ACT_5`, `RST`) and `GND`.
5. **Re-run DRC:** Run `kicad-cli pcb drc` (and visually inspect 3D/2D views) after routing until **0 errors and 0 unconnected items**.
