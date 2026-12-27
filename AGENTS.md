# GEN7_ELEC Repository Instructions for Agents

Before creating, cloning, or editing any KiCad project in `GEN7_ELEC`:

1. **Read [`COMMON_PARTS.md`](COMMON_PARTS.md) first.** It documents standard GEN6 footprints, proven active ICs, GEN7 architecture additions (`LTC6812-1`, `LTC6820`, `SM91501ALE`, `DRV8803`, horizontal Mini-Fit Jr `5569-02A2`), and known GEN6 bugs to avoid.
2. **Use project-local libraries for new parts.** Place custom symbols, footprints, and 3D models inside `<project>/lib/` and register them via `${KIPRJMOD}/lib/...` in `<project>/sym-lib-table` and `<project>/fp-lib-table` (version 7). Do not assume global `RMC_*` libraries are present on every machine.
3. **Target KiCad 10.0** (`.kicad_sch` format `20260306`, `.kicad_pcb` format `20260206`).
4. **Run real verification.** Always verify schematic edits with `kicad-cli sch erc --severity-all` and PCB edits with `kicad-cli pcb drc`. Never rely on mock/stub ERC or DRC responses.
5. **Respect cross-repo boundaries.** Treat `GEN6_ELEC` as read-only reference material unless explicitly asked to edit it. Keep untracked datasheet PDFs untouched unless asked to commit them.
6. **Document firmware-impacting changes.** Whenever a schematic revision changes pin assignments or logic polarity (e.g., `DRV8803` active-HIGH vs BDUCU6 active-LOW, `LTC6820` SPI Mode 3), record them clearly in that board's `README.md`.
