"""Wi-Fi bulb holder board: 230 V side and low-voltage side on one small board.
x and y in millimetres, y up, seen from the front (the side with the supply and the relay).
The board stands upright in the case, with its top toward the bulb cap."""
import pathlib
import boardkit
from boardkit import Board, run, OX, OY
boardkit.WIDE = ("GND", "+3V3", "+5V", "COIL-")
MAINS = ("L_IN", "L_FUSED", "N", "LAMP")

b = Board("wifi_bulb_board", "Wi-Fi bulb board", version="0.1", date="2026-12-26",
          outline=[(-19, -0.8), (19, -0.8), (19, 45.8), (-19, 45.8), (-19, 39.0, .5), (-14.6, 39.0, .5), (-14.6, 19.2, .5), (-19, 19.2, .5)], radius=1.0,
          texts=[("230 V", 16.8, 17.0, {"size": 1.2, "rot": 90}), ("T2A 250V", 1.4, 1.0, {"size": .8}),
                 ("230 V", 13.2, 21.4, {"size": 1.2, "back": True}), ("5V D- D+ G B", 18.0, 37.7, {"size": .8, "rot": 90, "back": True})],
          notes=["Below y = 19 mm everything is live. At least 6.4 mm lie between the 230 V side and the low-voltage side, over the surface.",
                 "Pins as in the program: IO4 relay (HIGH = on), IO1 temperature. IO2, IO8 and IO9 only matter at the start.",
                 "The USB pads are for a table test with the mains unplugged. Never connect a computer while the board has 230 V."])
b.warning = "230 V ON THIS BOARD. It belongs in a closed, insulating, flame-retardant case, and only a qualified person may build and test it."
b.fed = ["L_IN", "L_FUSED", "N"]

M = "230 V side"
W = "Connector_Wire:SolderWire-0.75sqmm_1x01_D1.25mm_OD2.3mm"
def wire(ref, value, net, at): b.add(ref, "Connector_Generic:Conn_01x01", W, value, {1: net}, at, 0, "", "Hole for a soldered 0.75 mm2 wire", M, bom=False)
wire("J1", "L IN", "L_IN", (9.5, 3.0)); wire("J2", "N IN", "N", (-16.4, 1.7)); wire("J3", "N OUT", "N", (-16.4, 5.45)); wire("J4", "LAMP OUT", "LAMP", (15.6, 4.6))
b.add("F1", "Device:Fuse", "Fuse:Fuse_Littelfuse_395Series", "T2A 250V", {1: "L_FUSED", 2: "L_IN"}, (-1.2, 4.6), 0, "SR-5H-2A-AP", "Fuse, slow, 2 A, breaks 100 A at 250 V AC, 5.08 mm", M)
b.add("RV1", "Device:Varistor", "Varistor:RV_Disc_D7mm_W4mm_P5mm", "07D471K", {1: "N", 2: "L_FUSED"}, (-11.4, 5.2), 0, "07D471K", "Varistor 300 V AC, 7 mm disc", M)
b.add("U3", "Converter_ACDC:HLK-PM01", "Converter_ACDC:Converter_ACDC_Hi-Link_HLK-PMxx", "HLK-PM01", {1: "N", 2: "L_FUSED", 3: "GND", 4: "+5V"}, (-7.8, 12.0), 90, "HLK-PM01", "Sealed 5 V 3 W mains supply, isolated 3 kV", M)
b.add("K1", "Relay:G5NB", "Relay_THT:Relay_SPST_Omron_G5NB", "G5NB-1A-E DC5", {"13": "L_FUSED", "14": "LAMP", "A1": "+5V", "A2": "COIL-"}, (12.6, 28.5), 270, "Omron G5NB-1A-E DC5 or Hongfa HF46F-G/5-HS1", "Relay 5 V coil, 5 A 250 V AC", M)

R = "Relay driver"
b.add("Q1", "Transistor_BJT:SS8050", "Package_TO_SOT_SMD:SOT-23", "SS8050", {1: "Q_B", 2: "GND", 3: "COIL-"}, (6.4, 33.4), 0, "SS8050", "NPN transistor, SOT-23, pins 1 B, 2 E, 3 C", R)
b.res("R4", "1k", {1: "RELAY", 2: "Q_B"}, (2.6, 36.6), 0, block=R); b.res("R5", "10k", {1: "Q_B", 2: "GND"}, (2.6, 34.4), 0, block=R)
b.add("D1", "Diode:1N4148W", "Diode_SMD:D_SOD-123", "1N4148W", {1: "+5V", 2: "COIL-"}, (10.2, 31.4), 180, "1N4148W", "Diode, SOD-123, takes the coil's kick", R)

P = "3.3 V supply"
b.add("U2", "Regulator_Linear:AP2112K-3.3", "Package_TO_SOT_SMD:SOT-23-5", "AP2112K-3.3", {1: "+5V", 2: "GND", 3: "+5V", 4: None, 5: "+3V3"}, (9.2, 41.6), 0, "AP2112K-3.3TRG1 (or ME6211C33M5G)", "3.3 V regulator, SOT-23-5", P)
b.cap("C1", "22uF", {1: "+5V", 2: "GND"}, (5.6, 41.6), 90, "0805", "X5R 10 V", P); b.cap("C2", "22uF", {1: "+3V3", 2: "GND"}, (12.6, 41.6), 90, "0805", "X5R 10 V", P)

E = "ESP32-C3 module"
b.add("U1", "RF_Module:ESP32-C3-WROOM-02", "RF_Module:ESP32-C3-WROOM-02", "ESP32-C3-WROOM-02",
      {1: "+3V3", 2: "EN", 3: "RELAY", 4: None, 5: None, 6: None, 7: "IO8", 8: "BOOT", 9: "GND", 10: None, 11: None, 12: None, 13: "USB_D-", 14: "USB_D+", 15: None, 16: "IO2", 17: "TEMP", 18: None, 19: "GND"},
      (-7.65, 29.1), 270, "ESP32-C3-WROOM-02-H4 (105 C) or -N4", "Wi-Fi module with antenna, 4 MB", E)
b.cap("C3", "100nF", {1: "+3V3", 2: "GND"}, (-9.0, 41.0), 0, block=E); b.res("R1", "10k", {1: "+3V3", 2: "EN"}, (-9.0, 43.3), 0, block=E)
b.cap("C4", "1uF", {1: "EN", 2: "GND"}, (-5.0, 41.0), 0, block=E); b.res("R2", "10k", {1: "+3V3", 2: "IO8"}, (-5.0, 43.3), 0, block=E); b.res("R3", "10k", {1: "+3V3", 2: "IO2"}, (2.6, 27.2), 0, block=E)

T = "Temperature, near the relay"
b.add("TH1", "Device:Thermistor_NTC", "Resistor_SMD:R_0603_1608Metric", "10k NTC", {1: "TEMP", 2: "GND"}, (2.6, 32.0), 0, "10k 1% B3950 0603", "Heat sensor 10 k, B 3950, 0603", T)
b.res("R6", "10k", {1: "+3V3", 2: "TEMP"}, (2.6, 29.6), 0, block=T); b.cap("C5", "100nF", {1: "TEMP", 2: "GND"}, (7.0, 25.9), 0, block=T)

b.add("J5", "Connector_Generic:Conn_01x05", "Connector_PinHeader_2.54mm:PinHeader_1x05_P2.54mm_Vertical", "USB, TABLE ONLY", {1: "+5V", 2: "USB_D-", 3: "USB_D+", 4: "GND", 5: "BOOT"}, (16.0, 42.6), 0, "", "Holes for a cut USB cable", "First program (mains unplugged)", bom=False)
b.back = ("Q1", "R1", "R2", "R3", "R4", "R5", "R6", "D1", "U1", "U2", "C1", "C2", "C3", "C4", "C5", "TH1")

# Low-voltage copper stays in here, 6.4 mm or more from everything live
b.ground_area = [(-14.2, 19.8), (0.3, 19.8), (0.3, 25.0), (18.6, 25.0), (18.6, 45.4), (-18.6, 45.4), (-18.6, 39.4), (-14.2, 39.4)]
# 230 V copper on both sides, 2 mm wide or more
POLY = {"L_FUSED": [(-7.2, 2.2), (0.2, 2.6), (0.2, 6.6), (-1.0, 9.6), (1.4, 10.3), (5.0, 12.6), (8.9, 16.0), (8.9, 18.0), (7.0, 18.0), (3.6, 14.6), (0.6, 12.9), (-3.8, 13.0), (-3.8, 10.8), (-3.2, 6.8), (-7.2, 5.4)],
        "N": [(-17.7, 0.4), (-15.1, 0.4), (-10.4, 4.0), (-10.4, 6.6), (-6.8, 10.8), (-6.8, 13.0), (-8.8, 13.0), (-12.6, 8.0), (-17.7, 6.8)],
        "L_IN": [(2.8, 3.4), (8.6, 1.5), (11.0, 1.5), (11.0, 4.4), (5.0, 5.9), (2.8, 5.9)],
        "LAMP": [(6.8, 8.9), (12.4, 8.9), (14.1, 6.6), (14.1, 3.1), (17.1, 3.1), (17.1, 7.4), (13.6, 11.1), (6.8, 11.1)]}
def before_ground(brd):
    import pcbnew
    mm = pcbnew.FromMM
    for z in list(brd.Zones()):
        if z.GetZoneName() == "no low voltage here": brd.Delete(z)
    for net, pts in POLY.items():
        for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
            z = pcbnew.ZONE(brd); z.SetLayer(layer); z.SetNet(brd.FindNet("/" + net)); z.SetZoneName(net + " " + brd.GetLayerName(layer)); z.SetAssignedPriority(5); o = z.Outline(); o.NewOutline()
            for x, y in pts: o.Append(mm(OX + x), mm(OY - y))
            z.SetLocalClearance(mm(2.5)); z.SetMinThickness(mm(0.5)); z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL); brd.Add(z)
def before_routing(brd, path):
    """The router may only use the low-voltage part."""
    import pcbnew
    mm = pcbnew.FromMM
    fps = {f.GetReference(): f for f in brd.GetFootprints()}
    # The supply's edge lies 1 mm behind the antenna's start. That is a choice, not a mistake
    for q in fps["U1"].Zones(): q.SetDoNotAllowFootprints(False)
    edge = pcbnew.SHAPE_POLY_SET(); brd.GetBoardPolygonOutlines(edge); edge.Inflate(-mm(0.1), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(0.01))
    inside = lambda bb: all(edge.Contains(pcbnew.VECTOR2I(x, y)) for x in (bb.GetLeft(), (bb.GetLeft() + bb.GetRight()) // 2, bb.GetRight()) for y in (bb.GetTop(), (bb.GetTop() + bb.GetBottom()) // 2, bb.GetBottom()))
    pads = lambda side: [q.GetBoundingBox() for f in fps.values() for q in f.Pads() if q.IsOnLayer(side)]
    hit = lambda a, c, g: a.GetLeft() - g < c.GetRight() and a.GetRight() + g > c.GetLeft() and a.GetTop() - g < c.GetBottom() and a.GetBottom() + g > c.GetTop()
    for r in ("U1", "U3"):          # body lines that would run over the edge or over other parts' pads
        for g in list(fps[r].GraphicalItems()):
            if g.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS) and (not inside(g.GetBoundingBox()) or any(hit(g.GetBoundingBox(), q, mm(.1)) for q in pads(pcbnew.F_Cu if g.GetLayer() == pcbnew.F_SilkS else pcbnew.B_Cu))): fps[r].Delete(g)
    for g in list(fps["U3"].GraphicalItems()):      # this line would touch the name N OUT
        if g.GetLayer() == pcbnew.F_SilkS and g.GetBoundingBox().GetWidth() > mm(8) and g.GetBoundingBox().GetHeight() < mm(1) and g.GetBoundingBox().GetBottom() > mm(91): fps["U3"].Delete(g)
    # The hole beside the supply: its name must not end up under the supply
    fps["J3"].Reference().SetVisible(False)
    for d in brd.GetDrawings():
        if getattr(d, "GetText", None) and d.GetText() == "N OUT": d.SetTextAngleDegrees(0); d.SetTextSize(pcbnew.VECTOR2I(mm(.8), mm(.8))); d.SetTextThickness(mm(.13)); d.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); d.SetPosition(pcbnew.VECTOR2I(mm(OX - 16.1), mm(OY - 7.7)))
    # Names of the parts on the back
    busy = pads(pcbnew.B_Cu) + [g.GetBoundingBox() for f in fps.values() for g in f.GraphicalItems() if g.GetLayer() == pcbnew.B_SilkS] + [d.GetBoundingBox() for d in brd.GetDrawings() if d.GetLayer() == pcbnew.B_SilkS]
    for ref in b.back:
        f = fps[ref]; t = f.Reference(); t.SetLayer(pcbnew.B_SilkS); t.SetMirrored(True); t.SetTextSize(pcbnew.VECTOR2I(mm(.8), mm(.8))); t.SetTextThickness(mm(.13)); c = f.GetPosition(); ok = False
        if ref == "U1": t.SetPosition(c); t.SetVisible(False); continue
        for d in (1.4, 1.6, 1.9, 2.2, 2.6, 3.0, 3.4):
            for dx, dy, rot in ((0, -d, 0), (0, d, 0), (d + .6, 0, 90), (-d - .6, 0, 90), (d + 1, 0, 0), (-d - 1, 0, 0), (1, d, 0), (-1, d, 0), (1, -d, 0), (-1, -d, 0)):
                t.SetTextAngleDegrees(rot); t.SetPosition(pcbnew.VECTOR2I(c.x + mm(dx), c.y + mm(dy))); bb = t.GetBoundingBox()
                if inside(bb) and not any(hit(bb, q, mm(.12)) for q in busy): ok = True; busy.append(bb); break
            if ok: break
        t.SetVisible(ok)
        if not ok: print("no place for the name", ref)
    z = pcbnew.ZONE(brd); z.SetIsRuleArea(True); z.SetZoneName("no low voltage here"); z.SetLayerSet(pcbnew.LSET.AllCuMask()); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    (z.SetDoNotAllowZoneFills if hasattr(z, "SetDoNotAllowZoneFills") else z.SetDoNotAllowCopperPour)(True)
    o = z.Outline(); o.NewOutline()
    for x, y in ((-19.5, -.5), (19.5, -.5), (19.5, 25.0), (0.3, 25.0), (0.3, 19.8), (-19.5, 19.8)): o.Append(mm(OX + x), mm(OY - y))
    brd.Add(z)
    rules = "(version 1)\n" + "\n".join(f'(rule "{n}" (constraint {k} (min {v}mm)) (condition "{c}"))' for n, k, v, c in (
        ("mains to low voltage, over the surface", "creepage", 6.4, "A.hasNetclass('Mains') && !B.hasNetclass('Mains')"),
        ("mains to low voltage, through the air", "clearance", 6.4, "A.hasNetclass('Mains') && !B.hasNetclass('Mains')"),
        ("mains to mains", "clearance", 2.5, "A.hasNetclass('Mains') && B.hasNetclass('Mains') && A.NetName != B.NetName"),
        ("mains to mains, over the surface", "creepage", 2.5, "A.hasNetclass('Mains') && B.hasNetclass('Mains') && A.NetName != B.NetName"),
        ("mains to the edge", "edge_clearance", 1.0, "A.hasNetclass('Mains')")))
    pathlib.Path(path).with_suffix(".kicad_dru").write_text(rules + "\n")
b.before_ground, b.before_routing = before_ground, before_routing
def router_file(t):
    import re
    for n in MAINS: t = re.sub(r'\(net "?/%s"?\s*\(pins[^)]*\)\s*\)' % n, "", t); t = re.sub(r'(\(class [^()]*?)"?/%s"?(?=[\s)])' % n, r"\1", t)
    return t
b.router_file = router_file
import json
_write = boardkit.write_project
def write_project(b, folder):
    _write(b, folder); f = folder / f"{b.name}.kicad_pro"; p = json.loads(f.read_text()); c = dict(p["net_settings"]["classes"][1], name="Mains", track_width=2.0, clearance=2.5, priority=1)
    p["net_settings"]["classes"].append(c); p["net_settings"]["netclass_patterns"] += [{"netclass": "Mains", "pattern": "/" + n} for n in MAINS]
    p["board"]["design_settings"]["rules"]["min_through_hole_diameter"] = 0.2; f.write_text(json.dumps(p, indent=2))
boardkit.write_project = write_project
run(b)
