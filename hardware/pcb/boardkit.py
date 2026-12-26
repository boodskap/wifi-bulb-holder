"""boardkit: turns a short board.py into a normal KiCad 9 project (schematic, board, rules).
Runs inside the KiCad container; build.sh calls it. See ../README.md.

Positions are in millimetres in the CASE's own x and y (y up), so numbers can be copied from the 3D design.
Rotation is counter-clockwise, seen from above."""
import json, math, os, pathlib, re, shutil, subprocess, sys, uuid

KIT = pathlib.Path(__file__).resolve().parent.parent
SYM_DIR = pathlib.Path("/usr/share/kicad/symbols")
FP_DIR = pathlib.Path("/usr/share/kicad/footprints")
OX, OY = 150.0, 100.0          # where the case's 0, 0 lies on KiCad's page
POWER = ("GND", "+3V3")        # drawn as power symbols; every other net gets a label
WIDE = ("GND", "+3V3", "+5V", "BAT+", "BAT_IN", "PANEL+", "SOLAR", "BUZZ+", "*_PWR")   # nets with wide tracks

def uid(s): return str(uuid.uuid5(uuid.NAMESPACE_URL, "boodskap-pcb/" + s))

# ---------- reading KiCad's own symbol files ----------
def parse(text):
    stack, cur = [], []
    for m in re.finditer(r'"((?:[^"\\]|\\.)*)"|([()])|([^\s()"]+)', text):
        if m[2] == "(": stack.append(cur); cur = []
        elif m[2] == ")": done = cur; cur = stack.pop(); cur.append(done)
        elif m[3] is not None: cur.append(m[3])
        else: cur.append('"' + m[1] + '"')
    return cur[0]
def dump(x, d=0):
    if not isinstance(x, list): return x
    if all(not isinstance(i, list) for i in x): return "(" + " ".join(x) + ")"
    pad = "\n" + "  " * (d + 1)
    return "(" + "".join((pad if isinstance(i, list) else (" " if n else "")) + dump(i, d + 1) for n, i in enumerate(x)) + ")"
def kids(x, name): return [i for i in x if isinstance(i, list) and i and i[0] == name]
def bare(s): return s.strip('"')
_libs = {}
def symbol(lib_id):
    lib, name = lib_id.split(":")
    if lib not in _libs:
        _libs[lib] = parse(((KIT / "lib" / "boodskap.kicad_sym") if lib == "boodskap" else SYM_DIR / (lib + ".kicad_sym")).read_text())
    table = {bare(s[1]): s for s in kids(_libs[lib], "symbol")}
    if name not in table: raise SystemExit(f"No symbol {lib_id}")
    s = json.loads(json.dumps(table[name])); ext = kids(s, "extends")
    if ext:
        base = json.loads(json.dumps(table[bare(ext[0][1])])); old = bare(base[1])
        own = {bare(p[1]): p for p in kids(s, "property")}
        base = [own.pop(bare(i[1]), i) if isinstance(i, list) and i[0] == "property" else i for i in base]
        for i in base:
            if isinstance(i, list) and i[0] == "symbol": i[1] = i[1].replace(old + "_", name + "_")
        s = base
    s[1] = f'"{lib_id}"'
    for i in kids(s, "symbol"): i[1] = i[1]
    return s
def pins(sym):
    out = []
    for unit in kids(sym, "symbol"):
        for p in kids(unit, "pin"):
            at = kids(p, "at")[0]
            out.append(dict(num=bare(kids(p, "number")[0][1]), name=bare(kids(p, "name")[0][1]), x=float(at[1]), y=float(at[2]), a=int(float(at[3]))))
    return out

# ---------- the board description ----------
class Part:
    def __init__(s, ref, sym, fp, value, nets, at, rot=0, mpn="", note="", block="", names=None, dnp=False, ref_at=None, bom=True):
        s.__dict__.update(ref=ref, sym=sym, fp=fp, value=value, nets={str(k): v for k, v in nets.items()}, at=at, rot=rot, mpn=mpn,
                          note=note, block=block, names=names or {}, dnp=dnp, ref_at=ref_at, bom=bom)
class Board:
    def __init__(s, name, title, outline, radius=1.0, version="0.1", date="2026-12-25", holes=(), texts=(), cutouts=(), notes=()):
        s.name, s.title, s.outline, s.radius, s.version, s.date = name, title, outline, radius, version, date
        s.holes, s.texts, s.cutouts, s.notes, s.parts = list(holes), list(texts), list(cutouts), list(notes), []
    def add(s, *a, **k):
        p = Part(*a, **k)
        if any(q.ref == p.ref for q in s.parts): raise SystemExit("Two parts are called " + p.ref)
        s.parts.append(p); return p

    # ----- shared circuits -----
    def core(s, xiao, wio, rot, d0="D0", d6="D6", d7="D7"):
        """XIAO nRF52840 and its LoRa board side by side. xiao and wio are their middles; put wio 18.6 mm from xiao,
        on the side of the XIAO's 5V pin, so that the seven lines between them run straight.
        d0, d6, d7 are net names, or None where a pin is free. Pins follow sensor_node.h: don't change them."""
        B = "Processor and radio"
        s.add("U1", "boodskap:XIAO_nRF52840", "boodskap:XIAO_nRF52840_Pins", "XIAO nRF52840", {1: d0, 2: "LORA_DIO1", 3: "LORA_RST", 4: "LORA_BUSY",
              5: "LORA_NSS", 6: "LORA_RXEN", 7: d6, 8: d7, 9: "LORA_SCK", 10: "LORA_MISO", 11: "LORA_MOSI", 12: "+3V3", 13: "GND", 14: "+5V", 15: "BAT+", 16: "GND"},
              xiao, rot, "Seeed 102010710 (kit)", "XIAO of the kit, with its pins", B)
        # Pin 1 stays open on purpose: the LoRa board has 10 k to 3V3 and a push button on it, which would disturb D0.
        s.add("U2", "boodskap:Wio-SX1262_for_XIAO", "boodskap:Wio-SX1262_FaceDown", "Wio-SX1262 (kit)", {1: None, 2: "LORA_DIO1", 3: "LORA_RST", 4: "LORA_BUSY",
              5: "LORA_NSS", 6: "LORA_RXEN", 7: None, 8: None, 9: "LORA_SCK", 10: "LORA_MISO", 11: "LORA_MOSI", 12: "+3V3", 13: "GND", 14: None},
              wio, rot, "Two 1x7 pin headers, 2.54 mm", "LoRa board of the kit, face down on two 1x7 pin headers", B)
    def radio_caps(s, c10u, c100n, rot10=0, rot100=0):
        B = "Processor and radio"
        s.cap("C1", "10uF", {1: "+3V3", 2: "GND"}, c10u, rot10, "0805", "X5R 10 V", B); s.cap("C2", "100nF", {1: "+3V3", 2: "GND"}, c100n, rot100, "0805", "X7R 16 V", B)
    def battery(s, plug, fet, res, plug_rot=0, fet_rot=0, res_rot=0):
        """Battery socket and protection against a reversed cell: a P-channel MOSFET that only conducts when plus is plus."""
        B = "Battery (check the plug with a meter, USB unplugged)"
        s.jst("J1", "PH", 2, "BATTERY", {1: "BAT_IN", 2: "GND"}, plug, plug_rot, {1: "+", 2: "-"}, B)
        s.add("Q1", "Transistor_FET:AO3401A", "Package_TO_SOT_SMD:SOT-23", "AO3401A", {1: "BAT_GATE", 2: "BAT+", 3: "BAT_IN"}, fet, fet_rot, "AO3401A", "P-channel MOSFET, SOT-23", B)
        s.res("R1", "100k", {1: "BAT_GATE", 2: "GND"}, res, res_rot, block=B)
    def solar(s, panel, switch, zener, schottky, panel_rot=0, switch_rot=0, zener_rot=0, schottky_rot=0):
        """Panel, heat switch against charging a hot cell, 5.1 V zener and Schottky diode into the XIAO's 5V pin."""
        B = "Solar charging, stopped by the heat switch"
        s.jst("J2", "XH", 2, "SOLAR", {1: "PANEL+", 2: "GND"}, panel, panel_rot, {1: "+", 2: "-"}, B)
        s.jst("J3", "XH", 3, "HEAT SW", {1: "PANEL+", 2: None, 3: "SOLAR"}, switch, switch_rot, {}, B)
        s.add("D1", "Diode:1N47xxA", "Diode_SMD:D_SMA", "5.1V 1W", {1: "SOLAR", 2: "GND"}, zener, zener_rot, "1SMA4733A", "Zener diode 5.1 V 1 W, SMA", B)
        s.add("D2", "Diode:1N5819", "Diode_SMD:D_SMA", "SS14", {1: "+5V", 2: "SOLAR"}, schottky, schottky_rot, "SS14", "Schottky diode 40 V 1 A, SMA (1N5819 type)", B)
    def pnp_switch(s, n, pin, out, q, rb, rp, q_rot=0, rb_rot=0, rp_rot=0, block="Power switch", base="1k"):
        """High-side switch from 3V3: pin LOW = on, as in the firmware. n is the number for Q and the resistors (R: n*2, n*2+1).
        With 22 uF or more behind the switch use base="4.7k": it limits the current while they fill up, and still gives about 30 mA."""
        a, b = 2 * n, 2 * n + 1
        s.add(f"Q{n}", "Transistor_BJT:SS8550", "Package_TO_SOT_SMD:SOT-23", "SS8550", {1: f"Q{n}_B", 2: "+3V3", 3: out}, q, q_rot, "SS8550", "PNP transistor, SOT-23, pins 1 B, 2 E, 3 C", block)
        s.res(f"R{a}", base, {1: pin, 2: f"Q{n}_B"}, rb, rb_rot, block=block); s.res(f"R{b}", "100k", {1: "+3V3", 2: f"Q{n}_B"}, rp, rp_rot, block=block)
    def res(s, ref, value, nets, at, rot=0, size="0805", block="", **k):
        m = {"0603": "0603_1608Metric", "0805": "0805_2012Metric", "1206": "1206_3216Metric"}[size]
        return s.add(ref, "Device:R", f"Resistor_SMD:R_{m}", value, nets, at, rot, f"{value} 1% {size}", f"Resistor {value}, {size}", block, **k)
    def cap(s, ref, value, nets, at, rot=0, size="0805", kind="X7R 16 V", block="", **k):
        m = {"0603": "0603_1608Metric", "0805": "0805_2012Metric", "1206": "1206_3216Metric"}[size]
        return s.add(ref, "Device:C", f"Capacitor_SMD:C_{m}", value, nets, at, rot, f"{value} {kind} {size}", f"Ceramic capacitor {value}, {kind}, {size}", block, **k)
    def jst(s, ref, kind, n, value, nets, at, rot=0, names=None, block="", **k):
        """JST socket. PH (2.0 mm) is for the battery only; XH (2.5 mm) for everything else, so that they can't be swapped."""
        fp = f"JST_PH_B{n}B-PH-K_1x0{n}_P2.00mm_Vertical" if kind == "PH" else f"JST_XH_B{n}B-XH-A_1x0{n}_P2.50mm_Vertical"
        return s.add(ref, f"Connector_Generic:Conn_01x0{n}", "Connector_JST:" + fp, value, nets, at, rot, f"B{n}B-PH-K-S" if kind == "PH" else f"B{n}B-XH-A",
                     f"JST {kind} socket, {n} pins, upright", block, names, **k)
    def wires(s, ref, n, value, nets, at, rot=0, names=None, block="", **k):
        return s.add(ref, f"Connector_Generic:Conn_01x0{n}", f"boodskap:Wires_1x0{n}_P2.54mm", value, nets, at, rot, "", f"{n} holes for soldered wires", block, names, bom=False, **k)

# ---------- schematic ----------
def net_name(n): return n if n in POWER else "/" + n
def write_schematic(b, folder):
    lib, body, flags = {}, [], []
    root = uid(b.name)
    fx = lambda extra="", s=1.27: f"(effects (font (size {s} {s})){extra})"
    def place(ref, lib_id, value, x, y, props="", rot=0, in_bom="yes", dnp="no", rxy=None, vxy=None, hide_ref=False, va=0):
        lib.setdefault(lib_id, symbol(lib_id))
        rxy, vxy = rxy or (x, y - 5), vxy or (x, y + 5)
        body.append(f'(symbol (lib_id "{lib_id}") (at {x:.2f} {y:.2f} {rot}) (unit 1) (exclude_from_sim no) (in_bom {in_bom}) (on_board yes) (dnp {dnp}) (uuid "{uid(b.name + ref)}")'
            f'\n  (property "Reference" "{ref}" (at {rxy[0]:.2f} {rxy[1]:.2f} 0) {fx(" (hide yes)" if hide_ref else "")})\n  (property "Value" "{value}" (at {vxy[0]:.2f} {vxy[1]:.2f} {va}) {fx()})\n  {props}'
            f'\n  (instances (project "{b.name}" (path "/{root}" (reference "{ref}") (unit 1)))))')
    npw = [0]
    def tie(net, x, y, dx, dy, crowded=False):
        """From a pin's end a short wire outward, then a power symbol or a label."""
        far = 2.54 + (7.62 if net == "GND" and crowded else 0)   # keeps ground clear of the supply symbol beside it
        ex, ey = x + far * dx, y + far * dy
        body.append(f'(wire (pts (xy {x:.2f} {y:.2f}) (xy {ex:.2f} {ey:.2f})) (stroke (width 0) (type default)) (uuid "{uid(f"{b.name}w{x}{y}")}"))')
        if net in POWER:
            npw[0] += 1
            rot = {("GND", 0, 1): 0, ("GND", 1, 0): 90, ("GND", -1, 0): 270, ("GND", 0, -1): 180, ("+3V3", 0, -1): 0, ("+3V3", 1, 0): 270, ("+3V3", -1, 0): 90, ("+3V3", 0, 1): 180}[(net, dx, dy)]
            place(f"#PWR{npw[0]:03d}", "power:" + net, net, ex, ey, rot=rot, in_bom="no", hide_ref=True, vxy=(ex + 5 * dx, ey + 4.2 * dy), va=90 if dx else 0)
        else:
            rot, just = {(1, 0): (0, "left"), (-1, 0): (180, "right"), (0, -1): (90, "left"), (0, 1): (270, "right")}[(dx, dy)]
            body.append(f'(label "{net}" (at {ex:.2f} {ey:.2f} {rot}) {fx(f" (justify {just} bottom)")} (uuid "{uid(f"{b.name}l{x}{y}")}"))')
    # Blocks are laid out from left to right in rows, each inside a frame with its name
    blocks = {}
    for p in b.parts: blocks.setdefault(p.block or "Other parts", []).append(p)
    X0, x, y, rowh, WIDTH = 15.24, 15.24, 25.4, 0, 400
    g = lambda v: round(v / 2.54) * 2.54
    for title, parts in blocks.items():
        cells, w, up, dn = [], 5.08, 0, 0
        for p in parts:
            ps = pins(symbol(p.sym))
            def room(d):  # how far labels stick out on each side
                return max([5.08 + 1.3 * len(p.nets.get(q["num"]) or "") for q in ps if {0: "l", 180: "r", 90: "d", 270: "u"}[q["a"]] == d], default=2.54)
            l = -min(q["x"] for q in ps) + room("l"); r = max(q["x"] for q in ps) + room("r")
            text = max(len(p.value), len(p.ref)) * 1.3
            r = max(r, text + 4 if len(ps) < 4 else text / 2)
            up = max(up, max(q["y"] for q in ps) + room("u") + 5); dn = max(dn, -min(q["y"] for q in ps) + room("d") + 5)
            cells.append((p, ps, w + l)); w += l + r + 2.54
        if x + w > WIDTH and x > X0: x = X0; y += rowh + 7.62; rowh = 0
        up, dn, w = g(up) + 2.54, g(dn) + 2.54, max(g(w) + 2.54, g(len(title) * 1.9 + 8))
        cy = g(y + up)
        body.append(f'(rectangle (start {x:.2f} {y:.2f}) (end {x + w:.2f} {y + up + dn:.2f}) (stroke (width 0.15) (type dash)) (fill (type none)) (uuid "{uid(b.name + "r" + title)}"))')
        body.append(f'(text "{title}" (exclude_from_sim no) (at {x + 1.5:.2f} {y - 1:.2f} 0) {fx(" (justify left bottom)", 1.8)} (uuid "{uid(b.name + "t" + title)}"))')
        for p, ps, cx in cells:
            cx = g(x + cx)
            hid = lambda k, v: f'(property "{k}" "{v}" (at {cx:.2f} {cy:.2f} 0) {fx(" (hide yes)")})'
            props = "\n  ".join([hid("Footprint", p.fp), hid("Datasheet", ""), hid("Description", p.note), hid("MPN", p.mpn)])
            small = len(ps) < 4 and not p.sym.startswith("Connector")
            hi, lo = max(q["y"] for q in ps), min(q["y"] for q in ps)
            place(p.ref, p.sym, p.value, cx, cy, props, in_bom="yes" if p.bom else "no", dnp="yes" if p.dnp else "no",
                  rxy=(cx + 5.6, cy - 1.6) if small and hi != lo else (cx, cy - hi - 4), vxy=(cx + 5.6 + 0.4 * len(p.value), cy + 1.2) if small and hi != lo else (cx, cy - lo + 4.4))
            seen = set()
            for q in ps:
                px, py = cx + q["x"], cy - q["y"]
                if (px, py) in seen: continue
                seen.add((px, py))
                dx, dy = {0: (-1, 0), 180: (1, 0), 90: (0, 1), 270: (0, -1)}[q["a"]]
                if q["num"] not in p.nets: raise SystemExit(f"{p.ref} pin {q['num']} ({q['name']}): give its net, or None if it stays open")
                n = p.nets[q["num"]]
                if n is None: body.append(f'(no_connect (at {px:.2f} {py:.2f}) (uuid "{uid(f"{b.name}n{px}{py}")}"))')
                else: tie(n, px, py, dx, dy, dx and len(ps) > 6)
        x += w + 7.62; rowh = max(rowh, up + dn)
    # Tells KiCad's check that ground is really fed
    x, y = X0 + 5.08, g(y + rowh + 20)
    for k, net in enumerate(getattr(b, "fed", ["GND"]), 1):
        place(f"#FLG{k:02d}", "power:PWR_FLAG", "PWR_FLAG", x, y, in_bom="no", hide_ref=True); tie(net, x, y, 0, 1); x += 12.7
    notes = "\\n".join(["PROTOTYPE. This board has not been made or tested. Someone qualified must review it before it is ordered.", getattr(b, "warning", "No mains voltage on this board.")] + b.notes)
    body.append(f'(text "{notes}" (exclude_from_sim no) (at {x + 15:.2f} {y - 5:.2f} 0) {fx(" (justify left top)", 1.8)} (uuid "{uid(b.name + "notes")}"))')
    libs = "\n".join(dump(s, 1) for s in lib.values())
    (folder / f"{b.name}.kicad_sch").write_text(f'(kicad_sch (version 20250114) (generator "eeschema") (generator_version "9.0") (uuid "{root}") (paper "A3")\n'
        f'(title_block (title "{b.title}") (date "{b.date}") (rev "{b.version}") (company "Boodskap, MIT licence") (comment 1 "Untested prototype"))\n(lib_symbols {libs})\n'
        + "\n".join(body) + '\n(sheet_instances (path "/" (page "1")))\n(embedded_fonts no))\n')

def write_project(b, folder):
    rules = {"max_error": 0.005, "min_clearance": 0.2, "min_connection": 0.2, "min_copper_edge_clearance": 0.3, "min_hole_clearance": 0.25, "min_hole_to_hole": 0.5,
             "min_through_hole_diameter": 0.3, "min_track_width": 0.2, "min_via_annular_width": 0.13, "min_via_diameter": 0.6, "min_text_height": 0.8, "min_text_thickness": 0.12, "min_silk_clearance": 0.0,
             "solder_mask_to_copper_clearance": 0.0, "use_height_for_length_calcs": True, "min_resolved_spokes": 1}
    cls = lambda name, track, clr, via, drill, prio: {"name": name, "track_width": track, "clearance": clr, "via_diameter": via, "via_drill": drill, "priority": prio, "bus_width": 12, "wire_width": 6,
        "diff_pair_gap": 0.25, "diff_pair_via_gap": 0.25, "diff_pair_width": 0.2, "line_style": 0, "microvia_diameter": 0.3, "microvia_drill": 0.1, "pcb_color": "rgba(0, 0, 0, 0.000)", "schematic_color": "rgba(0, 0, 0, 0.000)"}
    pro = {"board": {"design_settings": {"rules": rules, "rule_severities": {"lib_footprint_issues": "ignore", "lib_footprint_mismatch": "ignore", "missing_courtyard": "warning", "footprint_type_mismatch": "ignore"},
                                         "track_widths": [0, 0.25, 0.5], "via_dimensions": [{"diameter": 0, "drill": 0}, {"diameter": 0.6, "drill": 0.3}]}},
           "meta": {"filename": f"{b.name}.kicad_pro", "version": 3},
           "erc": {"rule_severities": {"lib_symbol_issues": "ignore", "lib_symbol_mismatch": "ignore", "footprint_link_issues": "ignore"}},
           "net_settings": {"classes": [cls("Default", 0.25, 0.2, 0.6, 0.3, 2147483647), cls("Power", 0.5, 0.2, 0.8, 0.4, 0)],
                            "meta": {"version": 4}, "netclass_patterns": [{"netclass": "Power", "pattern": p} for n in WIDE for p in ({n} if n in POWER else {n, "/" + n})]},
           "schematic": {"legacy_lib_dir": "", "legacy_lib_list": []}, "sheets": [[uid(b.name), "Root"]], "text_variables": {}}
    (folder / f"{b.name}.kicad_pro").write_text(json.dumps(pro, indent=2))
    (folder / "sym-lib-table").write_text('(sym_lib_table (version 7)\n  (lib (name "boodskap")(type "KiCad")(uri "${KIPRJMOD}/lib/boodskap.kicad_sym")(options "")(descr "Shared parts"))\n)\n')
    (folder / "fp-lib-table").write_text('(fp_lib_table (version 7)\n  (lib (name "boodskap")(type "KiCad")(uri "${KIPRJMOD}/lib/boodskap.pretty")(options "")(descr "Shared parts"))\n)\n')
    if (folder / "lib").exists(): shutil.rmtree(folder / "lib")
    shutil.copytree(KIT / "lib", folder / "lib")

# ---------- board ----------
def rounded(points, r):
    """Outline with rounded corners: a list of ("line", a, b) and ("arc", a, middle, b)."""
    n, cut = len(points), []
    for i in range(n):
        p, a, c = points[i], points[i - 1], points[(i + 1) % n]
        rr = p[2] if len(p) > 2 else r
        ua, uc = [(q[0] - p[0], q[1] - p[1]) for q in (a, c)]; la, lc = math.hypot(*ua), math.hypot(*uc)
        ua, uc = (ua[0] / la, ua[1] / la), (uc[0] / lc, uc[1] / lc)
        half = math.acos(max(-1, min(1, ua[0] * uc[0] + ua[1] * uc[1]))) / 2
        d = rr / math.tan(half) if rr else 0
        s, e = (p[0] + ua[0] * d, p[1] + ua[1] * d), (p[0] + uc[0] * d, p[1] + uc[1] * d)
        if rr:
            m = (ua[0] + uc[0], ua[1] + uc[1]); k = math.hypot(*m); h = rr / math.sin(half)
            mid = (p[0] + m[0] / k * (h - rr), p[1] + m[1] / k * (h - rr))
        else: mid = None
        cut.append((s, mid, e))
    out = []
    for i in range(n):
        s, mid, e = cut[i]
        if mid: out.append(("arc", s, mid, e))
        t = cut[(i + 1) % n][0]
        if math.hypot(e[0] - t[0], e[1] - t[1]) > 1e-6: out.append(("line", e, t))
    return out

def read_netlist(path):
    t = parse(path.read_text()); out = {}
    for n in kids(kids(t, "nets")[0], "net"):
        name = bare(kids(n, "name")[0][1])
        for node in kids(n, "node"): out[(bare(kids(node, "ref")[0][1]), bare(kids(node, "pin")[0][1]))] = name
    return out

def make_board(b, folder, dsn):
    import pcbnew
    mm = pcbnew.FromMM; P = lambda x, y: pcbnew.VECTOR2I(mm(OX + x), mm(OY - y))
    path = str(folder / f"{b.name}.kicad_pcb")
    if os.path.exists(path): os.remove(path)
    brd = pcbnew.NewBoard(path); nets = {}
    tb = brd.GetTitleBlock(); tb.SetTitle(b.title); tb.SetDate(b.date); tb.SetRevision(b.version); tb.SetComment(0, "Untested prototype")
    nodes = read_netlist(folder / "build" / "netlist.net")
    for name in sorted(set(nodes.values())):
        nets[name] = pcbnew.NETINFO_ITEM(brd, name); brd.Add(nets[name])
    def shape(kind, pts, layer=pcbnew.Edge_Cuts, w=0.1):
        s = pcbnew.PCB_SHAPE(brd); s.SetLayer(layer); s.SetWidth(mm(w))
        if kind == "line": s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(P(*pts[0])); s.SetEnd(P(*pts[1]))
        else: s.SetShape(pcbnew.SHAPE_T_ARC); s.SetArcGeometry(P(*pts[0]), P(*pts[1]), P(*pts[2]))
        brd.Add(s)
    for loop in [b.outline] + b.cutouts:
        for kind, *pts in rounded(loop, b.radius): shape(kind, pts)
    fps = {}
    for p in b.parts:
        lib, name = p.fp.split(":")
        fp = pcbnew.FootprintLoad(str((KIT / "lib" / "boodskap.pretty") if lib == "boodskap" else FP_DIR / (lib + ".pretty")), name)
        if fp is None: raise SystemExit(f"No footprint {p.fp}")
        fp.SetFPID(pcbnew.LIB_ID(lib, name)); fp.SetReference(p.ref); fp.SetValue(p.value); fp.Value().SetVisible(False)
        fp.SetPosition(P(*p.at)); fp.SetOrientationDegrees(p.rot); fp.SetPath(pcbnew.KIID_PATH("/" + uid(b.name + p.ref)))
        fp.SetSheetname("/"); fp.SetSheetfile(f"{b.name}.kicad_sch")
        for k, v in (("Description", p.note), ("MPN", p.mpn), ("Datasheet", "")): fp.SetField(k, v)
        for f in fp.GetFields():
            if not f.IsReference() and not f.IsValue(): f.SetVisible(False)
        fp.SetDNP(p.dnp); fp.SetExcludedFromBOM(not p.bom)
        if lib == "boodskap" and name.startswith("Wires"): fp.SetExcludedFromPosFiles(True)
        for pad in fp.Pads():
            n = nodes.get((p.ref, pad.GetNumber()))
            if n: pad.SetNet(nets[n])
        brd.Add(fp); fps[p.ref] = fp
        if p.ref in getattr(b, "back", ()): fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT); fp.SetOrientationDegrees(p.rot)
        # Tall parts and connectors keep their body drawing; text is added below
    for i, (x, y, d) in enumerate(b.holes, 1):
        fp = pcbnew.FootprintLoad(str(FP_DIR / "MountingHole.pretty"), {2.2: "MountingHole_2.2mm_M2", 2.7: "MountingHole_2.7mm_M2.5", 3.2: "MountingHole_3.2mm_M3"}[d])
        fp.SetReference(f"H{i}"); fp.SetPosition(P(x, y)); fp.Reference().SetVisible(False); fp.SetBoardOnly(True); fp.SetExcludedFromBOM(True); fp.SetExcludedFromPosFiles(True); brd.Add(fp)

    # ----- text -----
    def text(t, x, y, size=1.0, rot=0, layer=pcbnew.F_SilkS, bold=0.15):
        s = pcbnew.PCB_TEXT(brd); s.SetText(t); s.SetLayer(layer); s.SetPosition(P(x, y)); s.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size))); s.SetTextThickness(mm(bold))
        s.SetTextAngleDegrees(rot); s.SetMirrored(layer == pcbnew.B_SilkS); brd.Add(s); return s
    for t in b.texts: text(*t[:3], **(t[3] if len(t) > 3 else {})) if not (len(t) > 3 and t[3].get("back")) else text(*t[:3], layer=pcbnew.B_SilkS, **{k: v for k, v in t[3].items() if k != "back"})
    # Reference names, pin names and connector titles are put at the first free place round the part
    busy = []
    grow = lambda bb, m: (bb.GetLeft() - mm(m), bb.GetTop() - mm(m), bb.GetRight() + mm(m), bb.GetBottom() + mm(m))
    for fp in brd.GetFootprints():
        for pad in fp.Pads(): busy.append(grow(pad.GetBoundingBox(), 0.15))
        for g in fp.GraphicalItems():
            if g.GetLayer() == pcbnew.F_SilkS:
                big = g.GetClass() == "PCB_SHAPE" and g.GetShape() == pcbnew.SHAPE_T_RECT
                if big:
                    r = g.GetBoundingBox(); L, T, R, B = r.GetLeft(), r.GetTop(), r.GetRight(), r.GetBottom(); w = mm(.2)
                    busy += [(L - w, T - w, R + w, T + w), (L - w, B - w, R + w, B + w), (L - w, T - w, L + w, B + w), (R - w, T - w, R + w, B + w)]
                else: busy.append(grow(g.GetBoundingBox(), 0.1))
    for d in brd.GetDrawings():
        if d.GetClass() == "PCB_TEXT" and d.GetLayer() == pcbnew.F_SilkS: busy.append(grow(d.GetBoundingBox(), 0.1))
    edge = pcbnew.SHAPE_POLY_SET(); brd.GetBoardPolygonOutlines(edge)
    def free(bb):
        r = grow(bb, 0.0); m = mm(0.25)
        if any(r[0] < q[2] and r[2] > q[0] and r[1] < q[3] and r[3] > q[1] for q in busy): return False
        return all(edge.Contains(pcbnew.VECTOR2I(x, y)) for x in (r[0] - m, (r[0] + r[2]) // 2, r[2] + m) for y in (r[1] - m, r[3] + m))
    misses = []
    def settle(item, spots, what):
        for x, y, rot, size in spots:
            item.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size))); item.SetTextThickness(mm(0.15)); item.SetTextAngleDegrees(rot); item.SetPosition(pcbnew.VECTOR2I(int(x), int(y)))
            if free(item.GetBoundingBox()): busy.append(grow(item.GetBoundingBox(), 0.1)); return True
        misses.append(what); return False
    def around(bb, reach=(0.8, 1.2, 1.8, 2.1, 2.4, 2.6, 3.0, 3.4), shifts=(0, 1, -1, 2, -2, 3, -3)):
        cx, cy = (bb.GetLeft() + bb.GetRight()) / 2, (bb.GetTop() + bb.GetBottom()) / 2
        for size in (1.0, 0.8):
            for d in reach:
                for k in shifts:
                    s = mm(k)
                    yield cx + s, bb.GetTop() - mm(d), 0, size; yield cx + s, bb.GetBottom() + mm(d), 0, size
                    for sgn, edge_x in ((-1, bb.GetLeft()), (1, bb.GetRight())):
                        yield edge_x + sgn * mm(d), cy + s, 90, size; yield edge_x + sgn * mm(d + 0.6), cy + s, 0, size
    body = lambda fp: fp.GetBoundingBox(False)
    order = sorted(b.parts, key=lambda p: 0 if p.names else 1)
    for p in order:                       # pin names first: they matter most
        fp = fps[p.ref]
        for num, label in p.names.items():
            pad = fp.FindPadByNumber(str(num)); t = text(label, 0, 0); pp = pad.GetPosition(); bb = body(fp)
            vertical = abs(fp.GetOrientationDegrees()) % 180 > 45 if "JST" in p.fp else abs(fp.GetOrientationDegrees()) % 180 < 45
            spots = []
            for size in (1.0, 0.8):
                for d in (0.8, 1.2, 1.6, 2.2):
                    half = size * (0.45 * len(label)) if len(label) > 1 else size / 2
                    if vertical: spots += [(bb.GetRight() + mm(d - .5 + half), pp.y, 0, size), (bb.GetLeft() - mm(d - .5 + half), pp.y, 0, size)]
                    else:
                        flat = len(label) <= 2; hh = size / 2 if flat else half
                        spots += [(pp.x, bb.GetBottom() + mm(d - .5 + hh), 0 if flat else 90, size), (pp.x, bb.GetTop() - mm(d - .5 + hh), 0 if flat else 90, size)]
            # A name belongs beside its own pin: on a buzzer the far side of the body is next to the other one
            far = [q.GetPosition() for q in fp.Pads() if q.GetNumber() != pad.GetNumber() and q.GetNumber()]
            spots = [c for c in spots if all(math.hypot(c[0] - pp.x, c[1] - pp.y) + mm(.1) < math.hypot(c[0] - q.x, c[1] - q.y) for q in far)]
            if not settle(t, spots, f"pin name {label} of {p.ref}"): brd.Delete(t)
    for p in sorted(b.parts, key=lambda p: 0 if p.sym.startswith("Connector") else 1):
        fp = fps[p.ref]; r = fp.Reference(); r.SetLayer(pcbnew.F_SilkS)
        if p.sym.startswith("Connector"):
            t = text(p.value, 0, 0)
            if not settle(t, list(around(body(fp), (0.8, 1.2, 1.8, 2.1, 2.4, 2.6, 3.0, 3.4, 3.8, 4.2))), f"title {p.value}"): brd.Delete(t)
        if p.ref_at:
            r.SetPosition(P(p.at[0] + p.ref_at[0], p.at[1] + p.ref_at[1])); r.SetTextSize(pcbnew.VECTOR2I(mm(1), mm(1))); r.SetTextThickness(mm(.15)); r.SetTextAngleDegrees(0); busy.append(grow(r.GetBoundingBox(), 0.1))
        elif not settle(r, list(around(body(fp))), f"name {p.ref}"): r.SetVisible(False)
    # Name, version and address on the back, at the first place without pads
    back = [grow(p.GetBoundingBox(), 0.2) for fp in brd.GetFootprints() for p in fp.Pads()]
    lines = [text(l, 0, 0, size=s, layer=pcbnew.B_SilkS) for l, s in ((f"{b.title} v{b.version}", 1.0), ("github.com/boodskap", 1.0))]
    def fits(x, y, rot, lines):
        for k, l in enumerate(lines):
            dx, dy = (0, (k - 1) * 1.9) if rot == 0 else ((k - 1) * 1.9, 0)
            l.SetTextAngleDegrees(rot); l.SetPosition(P(x + dx, y - dy)); r = grow(l.GetBoundingBox(), 0.3)
            if any(r[0] < q[2] and r[2] > q[0] and r[1] < q[3] and r[3] > q[1] for q in back): return False
            if not all(edge.Contains(pcbnew.VECTOR2I(int(i), int(j))) for i in (r[0], (r[0] + r[2]) / 2, r[2]) for j in (r[1], r[3])): return False
        return True
    xs = [p[0] for p in b.outline]; ys = [p[1] for p in b.outline]
    grid = lambda v: [min(v) + i * 0.5 for i in range(int((max(v) - min(v)) * 2))]
    def sized(s):
        for l in lines: l.SetTextSize(pcbnew.VECTOR2I(mm(s), mm(s)))
        return True
    if not any(sized(s) and fits(x, y, rot, lines) for s in (1.2, 1.0, 0.8) for rot in (0, 90) for y in grid(ys) for x in grid(xs)): misses.append("the text on the back"); [brd.Delete(l) for l in lines]
    if misses: print("TEXT: no free place for", ", ".join(misses), "- names stay in the assembly drawing; move parts apart if a builder needs them on the board")
    if hasattr(b, "before_routing"): b.before_routing(brd, path)
    pcbnew.SaveBoard(path, brd)
    # Load again, so that the net classes of the project are used for the router
    # and with an outline 0.15 mm smaller, because the router keeps only the 0.2 mm track clearance from it
    brd = pcbnew.LoadBoard(path)
    small = pcbnew.SHAPE_POLY_SET(); brd.GetBoardPolygonOutlines(small); small.Inflate(-mm(0.15), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(0.01))
    for d in list(brd.GetDrawings()):
        if d.GetLayer() == pcbnew.Edge_Cuts: brd.Delete(d)
    for i in range(small.OutlineCount()):
        for loop in [small.Outline(i)] + [small.Hole(i, h) for h in range(small.HoleCount(i))]:
            pts = [loop.CPoint(k) for k in range(loop.PointCount())]
            for q, r in zip(pts, pts[1:] + pts[:1]):
                s = pcbnew.PCB_SHAPE(brd); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.05)); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(pcbnew.VECTOR2I(q.x, q.y)); s.SetEnd(pcbnew.VECTOR2I(r.x, r.y)); brd.Add(s)
    if not pcbnew.ExportSpecctraDSN(brd, str(dsn)): raise SystemExit("Could not write the router's file")
    # Second try for crowded boards: leave ground to the copper areas on both sides
    t = b.router_file(dsn.read_text()) if hasattr(b, "router_file") else dsn.read_text(); dsn.write_text(t); t2 = re.sub(r'\(net GND\s*\(pins[^)]*\)\s*\)', "", t); t2 = re.sub(r'(\(class [^()]*?)\bGND\b', r'\1', t2)
    dsn.with_name("board2.dsn").write_text(t2)
    # Third try: the same with supply tracks of 0.4 mm, still plenty for these currents
    dsn.with_name("board3.dsn").write_text(re.sub(r"\(width 500(\.0+)?\)", "(width 400)", t2))

def finish_board(b, folder):
    """Reads every result of the router, adds the ground areas and keeps the best one."""
    import pcbnew
    path = folder / f"{b.name}.kicad_pcb"; start = path.read_text(); best = None
    for ses in sorted((folder / "build").glob("*.ses")):
        path.write_text(start); left, vias, length = finish_one(b, folder, ses)
        print(f"  {ses.stem}: {left} connections missing, {vias} vias, {length:.0f} mm of track")
        if best is None or (left, vias) < best[0]: best = ((left, vias), path.read_text())
    if best is None: raise SystemExit("The router gave no result")
    path.write_text(best[1])

def finish_one(b, folder, ses):
    import pcbnew
    mm = pcbnew.FromMM
    path = str(folder / f"{b.name}.kicad_pcb"); brd = pcbnew.LoadBoard(path)
    if not pcbnew.ImportSpecctraSES(brd, str(ses)): raise SystemExit("Could not read the router's result")
    # The router sometimes leaves loose ends: take them away
    while True:
        brd.BuildConnectivity(); con = brd.GetConnectivity()
        loose = [t for t in brd.GetTracks() if t.GetClass() == "PCB_TRACK" and con.TestTrackEndpointDangling(t, False)]
        if not loose: break
        for t in loose: brd.Delete(t)
    xs = [p[0] for p in b.outline]; ys = [p[1] for p in b.outline]
    gnd = brd.FindNet("GND")
    if hasattr(b, "before_ground"): b.before_ground(brd)
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        z = pcbnew.ZONE(brd); z.SetLayer(layer); z.SetNet(gnd); z.SetZoneName("GND " + brd.GetLayerName(layer)); o = z.Outline(); o.NewOutline()
        for x, y in getattr(b, "ground_area", None) or ((min(xs) - 1, min(ys) - 1), (max(xs) + 1, min(ys) - 1), (max(xs) + 1, max(ys) + 1), (min(xs) - 1, max(ys) + 1)): o.Append(mm(OX + x), mm(OY - y))
        z.SetLocalClearance(mm(0.25)); z.SetMinThickness(mm(0.35)); z.SetThermalReliefGap(mm(0.3)); z.SetThermalReliefSpokeWidth(mm(0.4)); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        brd.Add(z)
    pcbnew.ZONE_FILLER(brd).Fill(brd.Zones()); pcbnew.SaveBoard(path, brd)
    f = pathlib.Path(path); t = f.read_text()
    if "(stackup" not in t:
        lay = lambda n, kind, extra: f'(layer "{n}" (type "{kind}") {extra})'
        f.write_text(t.replace("(setup", '(setup (stackup ' + " ".join([lay("F.SilkS", "Top Silk Screen", '(color "White")'), lay("F.Paste", "Top Solder Paste", ""), lay("F.Mask", "Top Solder Mask", '(color "Green") (thickness 0.01)'), lay("F.Cu", "copper", "(thickness 0.035)"),
            lay("dielectric 1", "core", '(thickness 1.51) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02)'), lay("B.Cu", "copper", "(thickness 0.035)"), lay("B.Mask", "Bottom Solder Mask", '(color "Green") (thickness 0.01)'),
            lay("B.Paste", "Bottom Solder Paste", ""), lay("B.SilkS", "Bottom Silk Screen", '(color "White")')]) + ' (copper_finish "HAL lead-free") (dielectric_constraints no))', 1))
    stitch(path, b)
    brd = pcbnew.LoadBoard(path); tracks = list(brd.GetTracks()); vias = sum(t.GetClass() == "PCB_VIA" for t in tracks); brd.BuildConnectivity()
    return brd.GetConnectivity().GetUnconnectedCount(False), vias, sum(pcbnew.ToMM(t.GetLength()) for t in tracks if t.GetClass() == "PCB_TRACK")

def stitch(path, b):
    """Joins the two ground areas with vias, about 5 mm apart, wherever both sides have room."""
    import pcbnew
    mm = pcbnew.FromMM; brd = pcbnew.LoadBoard(path); gnd = brd.FindNet("GND"); fills = []
    for z in brd.Zones():
        if z.GetIsRuleArea(): continue
        fills.append(z.GetFilledPolysList(z.GetFirstLayer()))
    done = [t.GetPosition() for t in brd.GetTracks() if t.GetClass() == "PCB_VIA" and t.GetNetname() == "GND"]
    xs = [p[0] for p in b.outline]; ys = [p[1] for p in b.outline]
    spots = [pcbnew.VECTOR2I(mm(OX + min(xs) + i * .5), mm(OY - min(ys) - j * .5)) for i in range(int((max(xs) - min(xs)) * 2)) for j in range(int((max(ys) - min(ys)) * 2))]
    pads = [(p.GetPosition(), max(p.GetSizeX(), p.GetSizeY()) / 2) for f in brd.GetFootprints() for p in f.Pads()]
    words = [d.GetBoundingBox() for d in brd.GetDrawings() if d.GetClass() == "PCB_TEXT"] + [f.Reference().GetBoundingBox() for f in brd.GetFootprints() if f.Reference().IsVisible()]
    clear = [s for s in spots if not any(w.GetLeft() - mm(.4) < s.x < w.GetRight() + mm(.4) and w.GetTop() - mm(.4) < s.y < w.GetBottom() + mm(.4) for w in words)]
    def add(where, size, drill, gap, only_new):
        inset = [f.CloneDropTriangulation() for f in fills]
        for f in inset: f.Inflate(-mm(size / 2 + 0.05), pcbnew.CORNER_STRATEGY_CHAMFER_ALL_CORNERS, mm(0.02))
        both = inset[0]; both.BooleanIntersection(inset[1])
        for k in range(both.OutlineCount()):          # every separate piece gets at least one
            one = pcbnew.SHAPE_POLY_SET(); one.AddOutline(both.Outline(k))
            for h in range(both.HoleCount(k)): one.AddHole(both.Hole(k, h))
            first = not any(one.Contains(q) for q in done)
            if only_new and not first: continue
            for s in where:
                if not one.Contains(s): continue
                if any(math.hypot(s.x - q.x, s.y - q.y) < r + mm(size / 2 + 0.25) for q, r in pads): continue
                if any(math.hypot(s.x - q.x, s.y - q.y) < mm(1 if first else gap) for q in done): continue
                v = pcbnew.PCB_VIA(brd); v.SetPosition(s); v.SetWidth(mm(size)); v.SetDrill(mm(drill)); v.SetNet(gnd); brd.Add(v); done.append(s); first = False
                if only_new: break
    add(clear, 0.8, 0.4, 5, False)
    add(spots, 0.6, 0.3, 5, True)      # small pieces that are still alone, also under printed words
    pcbnew.ZONE_FILLER(brd).Fill(brd.Zones()); pcbnew.SaveBoard(path, brd)

def run(b):
    """Called at the end of every board.py."""
    used = [n for p in b.parts for n in p.nets.values()]
    if used.count("+5V") == 1 and any(p.sym.startswith("boodskap:XIAO") for p in b.parts): next(p for p in b.parts if p.ref == "U1").nets["14"] = None   # no solar: 5V stays open
    step = sys.argv[1]; folder = pathlib.Path(os.environ["BOARD_DIR"]); (folder / "build").mkdir(exist_ok=True)
    if step == "schematic": write_project(b, folder); write_schematic(b, folder)
    elif step == "board": make_board(b, folder, folder / "build" / "board.dsn")
    elif step == "finish": finish_board(b, folder)
