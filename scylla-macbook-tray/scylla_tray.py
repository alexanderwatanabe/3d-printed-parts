# /// script
# requires-python = "==3.12.*"
# dependencies = ["build123d==0.14.0"]
# ///
# Run: uv run scylla_tray.py
# Axes in use (mm): x=0 laptop center; y=0 MacBook front edge, +y toward screen; z=0 desk.
# Prints in one piece standing on its front edge (+y up), along the bed diagonal.
from pathlib import Path
from build123d import *

# ---- Measured ----
DECK_H = 13.0             # desk to top of palm rest
KEYS_Y = 89.0             # front edge to the keys
TRACKPAD_W = 131.0        # measured 129, and 91 from each side (= 130.6)
BTN_W, BTN_H = 12.5, 6.5  # square silicone buttons
# ------------------
MAC_W, MAC_D = 312.6, 221.2
W, FRONT, REAR, T = 348.0, -90.0, 75.0, 6.0
RECESS = 2.75                   # depth of every button pocket
PROUD = BTN_H - RECESS          # how far buttons stand out; also the trackpad gap
Z0, Z1 = DECK_H + PROUD, DECK_H + PROUD + T   # underside over the deck, top
BASE = PROUD                    # body clears the desk by this, standing on its buttons
POCKET = BTN_W + 0.4
CUT = TRACKPAD_W / 2 + 5        # half-width of the keep-out around the trackpad
SIDE_X = MAC_W / 2 + 1.7        # inner face of the rear posts beside the MacBook
VENT_Y, VENT_Z = 10, 9          # side walls open below VENT_Z from here back to the posts, over the side vents
PALM = [(s * x, y) for s in (-1, 1) for x in (CUT + 8, 140) for y in (18, 60)]
LIP_X = (-132, -55, 55, 132)
DESK = [(x, -79) for x in (-165, -82, 0, 82, 165)] + [(s * 165, -13) for s in (-1, 1)] + [(s * 166, REAR - 8.5) for s in (-1, 1)]

assert T - RECESS >= 2, "pocket too deep for the plate"
assert REAR + 2 <= KEYS_Y, "tray reaches the keys"
assert all(abs(x) - BTN_W/2 > CUT for x, _ in PALM), "button over trackpad"

def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0+x1)/2, (y0+y1)/2, (z0+z1)/2) * Box(x1-x0, y1-y0, z1-z0)

def vol(s): return sum(q.volume for q in s.solids()) if s else 0

def wedge(x0, x1):
    "rear post whose front face rises at 45 degrees, so it prints upright without support"
    h = Z0 - BASE
    pts = [(REAR-17-h, Z0+.5), (REAR-17-h, Z0), (REAR-17, BASE), (REAR, BASE), (REAR, Z0+.5)]
    face = Plane.YZ * make_face(Polyline(*pts, close=True))
    return Pos(x0, 0, 0) * extrude(face, x1 - x0, dir=(1, 0, 0))

def tray():
    b = box(-W/2, W/2, FRONT, REAR, Z0, Z1)                   # plate
    b += box(-W/2, W/2, FRONT, -PROUD, BASE, Z1)              # solid front body; its rear face is the lip
    for x0 in (-W/2, W/2-4):                                  # side walls
        b += box(x0, x0+4, -PROUD-1, REAR, BASE, Z0+.5) - box(x0-1, x0+5, VENT_Y, REAR+1, 0, VENT_Z)
    b += wedge(SIDE_X, W/2) + wedge(-W/2, -SIDE_X)
    o = box(-W/2, W/2, FRONT, REAR, 0, Z1+1)
    vert = o.edges().filter_by(Axis.Z)
    o = chamfer(vert.filter_by(lambda e: e.center().Y < 0), 4)
    o = fillet(o.edges().filter_by(Axis.Z).filter_by(lambda e: e.center().Y > REAR-1), 5)
    b = b & o
    for x, y in DESK:
        b -= box(x-POCKET/2, x+POCKET/2, y-POCKET/2, y+POCKET/2, 0, BTN_H)
    for x, y in PALM:
        b -= box(x-POCKET/2, x+POCKET/2, y-POCKET/2, y+POCKET/2, DECK_H, Z0+RECESS)
    for x in LIP_X:
        b -= box(x-POCKET/2, x+POCKET/2, -PROUD-RECESS, 0, 0, Z0)
    return b

def check(b):
    assert len(b.solids()) == 1 and b.is_valid
    assert vol(b & box(-MAC_W/2, MAC_W/2, 0, MAC_D, 0, DECK_H)) < 1e-3, "hits MacBook"
    assert vol(b & box(-CUT, CUT, 0, MAC_D, 0, Z0)) < 1e-3, "in the trackpad gap"
    bb = b.bounding_box()
    print([round(v, 1) for v in (bb.size.X, bb.size.Y, bb.size.Z)], "cm3", round(b.volume/1e3))

if __name__ == "__main__":
    out = Path(__file__).parent / "print"; out.mkdir(exist_ok=True)
    b = tray(); check(b)
    strip = b & box(122, 200, FRONT-1, REAR+1, -1, Z1+1); check(strip)
    upright = Rot(0, 0, 45) * (Rot(90, 0, 0) * b.solids()[0])
    flat = Rot(180, 0, 0) * strip.solids()[0]                 # flat, top face down
    for n, s in {"tray": upright, "test-strip": flat}.items():
        bb = s.bounding_box()
        s = Pos(-bb.center().X, -bb.center().Y, -bb.min.Z) * s
        assert bb.size.X < 264 and bb.size.Y < 264 and bb.size.Z < 265
        print(n, "print size", bb.size)
        export_stl(s, str(out / f"{n}.stl"), tolerance=.02)
        export_step(s, str(out / f"{n}.step"))
