import math
from build123d import *

def make_hex_prism(af_mm, height_mm, z0_mm):
    r_circum = af_mm / math.sqrt(3.0)
    with BuildPart() as p:
        with BuildSketch(Plane.XY.offset(z0_mm)):
            RegularPolygon(radius=r_circum, side_count=6)
        extrude(amount=height_mm)
    return p.part

def set_meta(obj, label, rgb_hex):
    obj.label = label
    obj.color = Color(rgb_hex)
    return obj

# --- Shared Parametric Coordinates ---
RIVET_PTS = [(-45.0, -20.0), (45.0, -20.0), (-45.0, 20.0), (45.0, 20.0)]
PCB_CY = -12.0
PCB_HOLES = [(-45.0, PCB_CY - 20.0), (45.0, PCB_CY - 20.0),
             (-45.0, PCB_CY + 20.0), (45.0, PCB_CY + 20.0)]  # (±45, -32) & (±45, +8)

SHEET_T = 2.0
CARRIER_T = 3.5     # 3.5 mm FR4/PC-ABS with 2.2 mm deep rear hex pockets (1.3 mm flange)
HEX_POCKET_AF = 5.65
HEX_POCKET_D = 2.2
LO_SO_H = 8.0       # 8 mm lower nylon standoff (carrier -> TSAL_R)
PCB_T = 1.6
MID_SO_H = 20.0     # 20 mm mid nylon standoff (clears 14.2 mm Mini-Fit Jr + 5.8 mm latch room)
ISO_T = 1.6         # 1.6 mm 3D-printed UL94 V-0 isolation plate (2 mm perimeter overhang)
TOP_SO_H = 5.0      # 5 mm nylon spacer (clears TSAL_G_HVB bottom THT solder pins)
COV_SO_H = 14.0     # 14 mm cover standoff (clears 11 mm caps + 3 mm headroom)
COV_T = 1.6         # 1.6 mm 3D-printed top isolation cover (with Ø5 mm RV1 tuning hole)

Z_SHEET_BOT = -SHEET_T
Z_CARR_BOT = 0.0
Z_CARR_TOP = CARRIER_T                      # 3.5
Z_R_BOT = Z_CARR_TOP + LO_SO_H              # 11.5
Z_R_TOP = Z_R_BOT + PCB_T                   # 13.1
Z_ISO_BOT = Z_R_TOP + MID_SO_H              # 33.1
Z_ISO_TOP = Z_ISO_BOT + ISO_T               # 34.7
Z_G_BOT = Z_ISO_TOP + TOP_SO_H              # 39.7
Z_G_TOP = Z_G_BOT + PCB_T                   # 41.3
Z_COV_BOT = Z_G_TOP + COV_SO_H              # 55.3
Z_COV_TOP = Z_COV_BOT + COV_T               # 56.9

# 1. Sheet Metal Panel (with 4x Ø3.2 blind holes)
with BuildPart() as sm:
    with BuildSketch(Plane.XY.offset(Z_SHEET_BOT)):
        with Locations((0, -6.0)):
            Rectangle(130.0, 94.0)
    extrude(amount=SHEET_T)
    with Locations(*[(x, y, Z_SHEET_BOT) for x, y in RIVET_PTS]):
        Cylinder(1.6, SHEET_T, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
sheet_metal = set_meta(sm.part, "Sheet_Metal_Panel", "#7D8590")

# 2. Carrier Plate (3.5 mm FR4/PC-ABS) with R3 fillets, 4x rivet holes, 4x rear HEX anti-spin pockets
with BuildPart() as cp:
    with BuildSketch(Plane.XY.offset(Z_CARR_BOT)):
        with Locations((0, -6.0)):
            RectangleRounded(100.0, 62.0, radius=3.0)
    extrude(amount=CARRIER_T)
    with Locations(*[(x, y, Z_CARR_BOT) for x, y in RIVET_PTS]):
        Cylinder(1.6, CARRIER_T, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    for x, y in PCB_HOLES:
        with Locations((x, y, Z_CARR_BOT)):
            Cylinder(1.6, CARRIER_T, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
        pkt = make_hex_prism(HEX_POCKET_AF, HEX_POCKET_D, Z_CARR_BOT)
        with Locations((x, y, 0)):
            add(pkt, mode=Mode.SUBTRACT)
carrier_plate = set_meta(cp.part, "Carrier_Plate_3p5mm_HexPocket", "#C8A96E")

# 3. Blind Pop Rivets (x4) at (±45, ±20) — installed on BARE carrier plate BEFORE PCBs
rivet_solids = []
for i, (x, y) in enumerate(RIVET_PTS):
    with BuildPart() as rv:
        with Locations((x, y, Z_CARR_TOP)):
            Cylinder(3.2, 1.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
        with Locations((x, y, Z_SHEET_BOT)):
            Cylinder(1.55, SHEET_T + CARRIER_T, align=(Align.CENTER, Align.CENTER, Align.MIN))
        with Locations((x, y, Z_SHEET_BOT - 2.2)):
            Cylinder(2.7, 2.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    rivet_solids.append(set_meta(rv.part, f"Blind_Pop_Rivet_{i+1}", "#D0D6DC"))

# 4. Captive M3 Hex-Head Bolts (DIN 933, x4) trapped in rear hex pockets (cannot spin!)
bolt_solids = []
for i, (x, y) in enumerate(PCB_HOLES):
    head = make_hex_prism(5.5, 2.0, Z_CARR_BOT + 0.05)  # Z = 0.05 .. 2.05 inside 2.2 mm pocket
    with BuildPart() as bl:
        with Locations((x, y, 0)):
            add(head)
        with Locations((x, y, Z_CARR_BOT + 2.05)):
            Cylinder(1.48, 6.95, align=(Align.CENTER, Align.CENTER, Align.MIN))  # stud to Z=9.00
    bolt_solids.append(set_meta(bl.part, f"M3_Captive_HexBolt_{i+1}", "#B0BAC5"))

# 5. Lower 8 mm Hex M-F Standoffs (Ivory Nylon)
lo_so_solids = []
for i, (x, y) in enumerate(PCB_HOLES):
    hex_body = make_hex_prism(5.5, LO_SO_H, Z_CARR_TOP)
    with BuildPart() as so:
        with Locations((x, y, 0)):
            add(hex_body)
        with Locations((x, y, Z_CARR_TOP)):
            Cylinder(1.51, 5.70, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)  # bore to Z=9.20
        with Locations((x, y, Z_R_BOT)):
            Cylinder(1.48, 4.50, align=(Align.CENTER, Align.CENTER, Align.MIN))  # male stud to Z=16.00
    lo_so_solids.append(set_meta(so.part, f"Lower_Standoff_8mm_Nylon_{i+1}", "#F0EDE6"))

# 6. TSAL_R PCB (BOTTOM, Red) + HV slots + Mini-Fit Jr + Micro-Fit
with BuildPart() as pr:
    with BuildSketch(Plane.XY.offset(Z_R_BOT)):
        with Locations((0, PCB_CY)):
            Rectangle(100.0, 50.0)
    extrude(amount=PCB_T)
    with Locations(*[(x, y, Z_R_BOT) for x, y in PCB_HOLES]):
        Cylinder(1.6, PCB_T, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    with Locations((-22.5, PCB_CY + 14.0, Z_R_BOT)):
        Box(2.0, 12.0, PCB_T, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    with Locations((8.25, PCB_CY + 11.5, Z_R_BOT)):
        Box(2.0, 17.0, PCB_T, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    with Locations((8.25, PCB_CY - 11.0, Z_R_BOT)):
        Box(2.0, 18.0, PCB_T, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
tsal_r_pcb = set_meta(pr.part, "TSAL_R_PCB_Bottom", "#9E2A2B")

with BuildPart() as pr_minifit:
    for cy in [PCB_CY + 8.0, PCB_CY - 9.0]:
        with Locations((-43.0, cy, Z_R_TOP)):
            Box(13.8, 6.2, 14.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
tsal_r_minifit = set_meta(pr_minifit.part, "TSAL_R_MiniFitJr_5569", "#ECE9E2")

with BuildPart() as pr_microfit:
    for cy in [PCB_CY + 4.75, PCB_CY - 7.00]:
        with Locations((44.5, cy, Z_R_TOP)):
            Box(10.0, 9.6, 4.4, align=(Align.CENTER, Align.CENTER, Align.MIN))
tsal_r_microfit = set_meta(pr_microfit.part, "TSAL_R_MicroFit", "#22252A")

# 7. Mid 20 mm Hex M-F Standoffs (Nylon — clears 14.2 mm Mini-Fit Jr + 5.8 mm latch room)
mid_so_solids = []
for i, (x, y) in enumerate(PCB_HOLES):
    hex_body = make_hex_prism(5.5, MID_SO_H, Z_R_TOP)
    with BuildPart() as so:
        with Locations((x, y, 0)):
            add(hex_body)
        with Locations((x, y, Z_R_TOP)):
            Cylinder(1.51, 3.10, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)  # bore to Z=16.20
        with Locations((x, y, Z_ISO_BOT)):
            Cylinder(1.48, 4.50, align=(Align.CENTER, Align.CENTER, Align.MIN))  # male stud to Z=37.60
    mid_so_solids.append(set_meta(so.part, f"Mid_Standoff_20mm_Nylon_{i+1}", "#E5E0D5"))

# 8. 3D-Printed HV Isolation Plate (104 x 54 x 1.6 mm, UL94 V-0 PC/ABS/PETG, safety orange)
with BuildPart() as ip:
    with BuildSketch(Plane.XY.offset(Z_ISO_BOT)):
        with Locations((0, PCB_CY)):
            RectangleRounded(104.0, 54.0, radius=3.0)
    extrude(amount=ISO_T)
    with Locations(*[(x, y, Z_ISO_BOT) for x, y in PCB_HOLES]):
        Cylinder(1.6, ISO_T, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
iso_plate = set_meta(ip.part, "HV_Isolation_Plate_3DP", "#EA580C")

# 9. Top 5 mm Hex M-F Spacers (Ivory Nylon — clamps isolation plate & clears TSAL_G_HVB THT pins)
top_so_solids = []
for i, (x, y) in enumerate(PCB_HOLES):
    hex_body = make_hex_prism(5.5, TOP_SO_H, Z_ISO_TOP)
    with BuildPart() as so:
        with Locations((x, y, 0)):
            add(hex_body)
        with Locations((x, y, Z_ISO_TOP)):
            Cylinder(1.51, 3.10, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)  # bore to Z=37.80
        with Locations((x, y, Z_G_BOT)):
            Cylinder(1.48, 4.50, align=(Align.CENTER, Align.CENTER, Align.MIN))  # male stud to Z=44.20
    top_so_solids.append(set_meta(so.part, f"Top_Spacer_5mm_Nylon_{i+1}", "#F0EDE6"))

# 10. TSAL_G_HVB PCB (TOP, Green)
with BuildPart() as pg:
    with BuildSketch(Plane.XY.offset(Z_G_BOT)):
        with Locations((0, PCB_CY)):
            Rectangle(100.0, 50.0)
    extrude(amount=PCB_T)
    with Locations(*[(x, y, Z_G_BOT) for x, y in PCB_HOLES]):
        Cylinder(1.6, PCB_T, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
tsal_g_pcb = set_meta(pg.part, "TSAL_G_HVB_PCB_Top", "#1E6B3A")

with BuildPart() as pg_conn:
    for cy in [PCB_CY + 4.75, PCB_CY - 7.00]:
        with Locations((44.5, cy, Z_G_TOP)):
            Box(10.0, 9.6, 4.4, align=(Align.CENTER, Align.CENTER, Align.MIN))
    with Locations((-22.25, PCB_CY - 19.5, Z_G_TOP)):
        Box(9.6, 10.0, 4.4, align=(Align.CENTER, Align.CENTER, Align.MIN))
    with Locations((-4.5, PCB_CY - 19.5, Z_G_TOP)):
        Box(12.6, 10.0, 4.4, align=(Align.CENTER, Align.CENTER, Align.MIN))
tsal_g_conns = set_meta(pg_conn.part, "TSAL_G_HVB_MicroFit", "#22252A")

with BuildPart() as pg_rv1:
    with Locations((14.0, PCB_CY + 10.0, Z_G_TOP)):
        Box(4.8, 9.5, 10.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
tsal_g_rv1 = set_meta(pg_rv1.part, "TSAL_G_HVB_RV1_Trimpot", "#1D4ED8")

with BuildPart() as pg_caps:
    for cx, cy in [(22.0, PCB_CY + 16.0), (22.0, PCB_CY - 6.0), (22.0, PCB_CY - 17.0)]:
        with Locations((cx, cy, Z_G_TOP)):
            Cylinder(2.5, 11.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
tsal_g_caps = set_meta(pg_caps.part, "TSAL_G_HVB_Caps_11mm", "#2563EB")

# 11. Cover 14 mm Hex M-F Standoffs (Nylon — clears 11 mm caps + 3 mm headroom)
cov_so_solids = []
for i, (x, y) in enumerate(PCB_HOLES):
    hex_body = make_hex_prism(5.5, COV_SO_H, Z_G_TOP)
    with BuildPart() as so:
        with Locations((x, y, 0)):
            add(hex_body)
        with Locations((x, y, Z_G_TOP)):
            Cylinder(1.51, 3.10, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)  # bore to Z=44.40
        with Locations((x, y, Z_COV_BOT)):
            Cylinder(1.48, 6.60, align=(Align.CENTER, Align.CENTER, Align.MIN))  # male stud to Z=61.90
    cov_so_solids.append(set_meta(so.part, f"Cover_Standoff_14mm_Nylon_{i+1}", "#E5E0D5"))

# 12. 3D-Printed Top Isolation Cover (104 x 54 x 1.6 mm, safety orange) with Ø5 mm RV1 tuning hole
with BuildPart() as tc:
    with BuildSketch(Plane.XY.offset(Z_COV_BOT)):
        with Locations((0, PCB_CY)):
            RectangleRounded(104.0, 54.0, radius=3.0)
    extrude(amount=COV_T)
    with Locations(*[(x, y, Z_COV_BOT) for x, y in PCB_HOLES]):
        Cylinder(1.6, COV_T, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    # IP2X finger-safe Ø5.0 mm screwdriver tuning access hole directly over RV1 trimpot at (14.0, -2.0)
    with Locations((14.0, PCB_CY + 10.0, Z_COV_BOT)):
        Cylinder(2.5, COV_T, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
top_cover = set_meta(tc.part, "Top_Isolation_Cover_3DP", "#EA580C")

# 13. Top M3 Nylon Washers + ISO 7040 Nyloc Nuts (steel hex + blue nylon locking collar)
washer_solids = []
nut_hex_solids = []
nut_collar_solids = []
for i, (x, y) in enumerate(PCB_HOLES):
    with BuildPart() as ws:
        with Locations((x, y, Z_COV_TOP)):
            Cylinder(3.5, 0.6, align=(Align.CENTER, Align.CENTER, Align.MIN))
            Cylinder(1.6, 0.6, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    washer_solids.append(set_meta(ws.part, f"M3_Nylon_Washer_{i+1}", "#F5F5F0"))

    nh = make_hex_prism(5.5, 2.6, Z_COV_TOP + 0.6)
    with BuildPart() as nhp:
        with Locations((x, y, 0)):
            add(nh)
        with Locations((x, y, Z_COV_TOP + 0.6)):
            Cylinder(1.51, 2.6, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    nut_hex_solids.append(set_meta(nhp.part, f"M3_Nyloc_Hex_{i+1}", "#8C96A4"))

    with BuildPart() as ncp:
        with Locations((x, y, Z_COV_TOP + 3.2)):
            Cylinder(2.5, 1.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
            Cylinder(1.51, 1.0, align=(Align.CENTER, Align.CENTER, Align.MIN), mode=Mode.SUBTRACT)
    nut_collar_solids.append(set_meta(ncp.part, f"M3_Nyloc_Collar_{i+1}", "#2563EB"))

parts = (
    [sheet_metal, carrier_plate]
    + rivet_solids
    + bolt_solids
    + lo_so_solids
    + [tsal_r_pcb, tsal_r_minifit, tsal_r_microfit]
    + mid_so_solids
    + [iso_plate]
    + top_so_solids
    + [tsal_g_pcb, tsal_g_conns, tsal_g_rv1, tsal_g_caps]
    + cov_so_solids
    + [top_cover]
    + washer_solids
    + nut_hex_solids
    + nut_collar_solids
)
result = Compound(children=parts)
