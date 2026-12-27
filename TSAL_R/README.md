# TSAL_R (GEN7)

Cloned from `GEN6_ELEC/tsal_r_v3` and upgraded to KiCad 10 (`20260206` PCB).

## Changes vs GEN6 (`tsal_r_v3`)

- **HV TS Taps (`J1`, `J2`) upgraded to Mini-Fit Jr:**
  - Replaced `Molex_Micro-Fit_3.0_43650-0200_1x02_P3.00mm_Horizontal` with separate horizontal 2-pin Molex Mini-Fit Jr housings (`Connector_Molex:Molex_Mini-Fit_Jr_5569-02A2_2x01_P4.20mm_Horizontal`) placed `9.10 mm` inward from the left board edge (`X = 24.10 mm`, `rot = 90°`), matching `BDUCU7` and `COMMON_PARTS.md`.
  - Both pins of `J1` (`TS+`) are shorted to `Net-(J1-Pin_1)` feeding `F1`. Both pins of `J2` (`TS-`) are shorted to `GND` (TS− domain).
  - Left HV divider/fuse column shifted right (`F1` `+5.2 mm`, `R3`/`R5`–`R9` `+4.0 mm`) and internal left HV milling slots + barrier silkscreen shifted right by `+2.5 mm` (`+3.0 mm` on the top silkscreen line) to preserve HV creepage and clear `J1`/`J2`.
- **Right-edge stacking alignment with `TSAL_G_HVB` (100×50 mm, 90×40 mm M3 holes):**
  - Swapped `J3` and `J4` positions to match `TSAL_G_HVB` (`Top = Output`, `Bottom = Power`) at identical board-relative coordinates:
    - **`J4` (Output):** `rel(90.25, 20.25)` → `(105.25, 95.25)`, `rot = -90°` — **Pin 1 = `/RED+`, Pin 2 = `GLV-`**
    - **`J3` (Power):** `rel(90.25, 32.00)` → `(105.25, 107.00)`, `rot = -90°` — **Pin 1 = `GLV+` (+12V), Pin 2 = `GLV-`**
  - Updated right-edge silkscreen labels (`RED+\nGLV-` / `GLV+\nGLV-`) to match the swapped connectors. All other original silkscreen text was kept as-is.
- **Mechanical stacking note:** The horizontal Mini-Fit Jr `5569-02A2` header is ~14.2 mm tall. When stacking `TSAL_R` with `TSAL_G_HVB`, either mount `TSAL_R` on top of the stack or use **≥ 16 mm standoffs** between the boards.

## Verification (KiCad 10.0.4)

- `kicad-cli sch erc --severity-all`: 19 violations (matches GEN6 baseline).
- `kicad-cli pcb drc --severity-all`: **0 unconnected items**, **0 new errors** (2 pre-existing `items_not_allowed` rule-area errors). Only expected `+6` `silk_edge_clearance` warnings (4 from `5569-02A2` front overhang, 2 from shifted slot near `D1` value/logo).
