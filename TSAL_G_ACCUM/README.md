# TSAL_G_ACCUM (GEN7)

Cloned from `GEN6_ELEC/TSALG_ACCUM_V2` (KiCad 10 format).

## Changes vs GEN6 (`TSALG_ACCUM_V2`)

- **HV TS Taps (`J1`, `J2`) upgraded to Mini-Fit Jr:**
  - Replaced `Molex_Micro-Fit_3.0_43650-0200_1x02_P3.00mm_Horizontal` with separate horizontal 2-pin Molex Mini-Fit Jr housings (`Connector_Molex:Molex_Mini-Fit_Jr_5569-02A2_2x01_P4.20mm_Horizontal`) placed `9.10 mm` inward from the left board edge (`X = 87.10 mm`, `rot = 90°`), matching `BDUCU7`, `TSAL_R`, and `COMMON_PARTS.md`.
  - Placed `J1` (`TS+`) at `(87.10, 81.50)` and `J2` (`TS-`) at `(87.10, 108.00)` for M4 mounting hole clearance (`H3` / `H4`).
  - Both pins of `J1` are shorted to `Net-(J1-Pin_1)` feeding `F1`; both pins of `J2` are shorted to `GND` (TS− domain).
  - Shifted the left HV divider/fuse column (`F1`, `R3`, `R5`, `R7`–`R10`) right by `+4.0 mm` to clear `J1`/`J2` and rerouted connected `F.Cu` tracks. All original silkscreen text was kept as-is.
- **LV Power connector (`J10`):** Unchanged; already uses `Pin 1 = +12V (Net-(D11-A))`, `Pin 2 = GLV-`.

## Verification (KiCad 10.0.4)

- `kicad-cli sch erc --severity-all`: 425 violations (matches GEN6 baseline).
- `kicad-cli pcb drc --severity-all`: **0 errors**, **0 unconnected items**, 10 warnings (6 baseline `lib_footprint_mismatch` + 4 expected `silk_edge_clearance` on `5569-02A2` front silkscreen overhang).
