# TSAL_G_HVB (GEN7)

Cloned from `GEN6_ELEC/TSAL_G_HVB_V2` (KiCad 10 format).

## Changes vs GEN6 (`TSAL_G_HVB_V2`)

- **Right-edge stacking alignment with `TSAL_R` (100×50 mm, 90×40 mm M3 holes):**
  - Nudged `J4` X by `-0.035 mm` (`180.285 → 180.250`) to align exactly with `TSAL_R` board-relative connector positions (`Top = Output`, `Bottom = Power`):
    - **`J4` (Output):** `rel(90.25, 20.25)` → `(180.25, 89.25)`, `rot = -90°` — **Pin 1 = `Net-(J4-Pin_1)` (`GN_LIGHT`), Pin 2 = `GND`**
    - **`J2` (Power):** `rel(90.25, 32.00)` → `(180.25, 101.00)`, `rot = -90°` — **Pin 1 = `VCC` (+12V), Pin 2 = `GND`**
- **⚠️ Harness-impacting Power pinout change (`J2`):**
  - **GEN6 (`TSAL_G_HVB_V2`):** `J2` Pin 1 = `GND`, Pin 2 = `VCC`
  - **GEN7 (`TSAL_G_HVB`):** `J2` **Pin 1 = `VCC` (+12V), Pin 2 = `GND`**
  - This unifies Power connector polarity with `TSAL_R` `J3`, `TSAL_G_ACCUM` `J10`, and both Output connectors. Updated the `J2` silkscreen label from `GND\nVCC` to `VCC\nGND`; all other original silkscreen text was kept as-is.
- **Mechanical stacking note:** When stacking with `TSAL_R` (whose horizontal Mini-Fit Jr `5569-02A2` headers are ~14.2 mm tall), mount `TSAL_G_HVB` on the bottom or use **≥ 16 mm standoffs** between the boards.

## Verification (KiCad 10.0.4)

- `kicad-cli sch erc --severity-all`: 190 violations (matches GEN6 baseline). Netlist confirms `J2.1 → VCC`, `J2.2 → GND`.
- `kicad-cli pcb drc --severity-all`: **0 errors**, **0 unconnected items**, 13 warnings (identical to GEN6 baseline).
