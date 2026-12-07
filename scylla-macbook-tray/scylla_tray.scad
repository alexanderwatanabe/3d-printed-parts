// SPDX-FileCopyrightText: 2026 Alexander Watanabe
// SPDX-License-Identifier: CERN-OHL-S-2.0
// Source: https://github.com/alexanderwatanabe/3d-printed-parts

// Scylla keyboard tray for the 14-inch MacBook Pro. All dimensions in mm.
// Axes in use: x=0 laptop center; y=0 MacBook front edge, +y toward the screen; z=0 desk.

// "tray" and "test-strip" are oriented for printing; "in-use" shows it on the laptop
part = "in-use"; // [in-use, tray, test-strip]

/* [MacBook] */
deck_height = 13;       // desk to top of palm rest
keys_y = 89;            // front edge to the keys
trackpad_width = 131;   // measured 129, and 91 from each side (= 130.6)
mac_width = 312.6;
mac_depth = 221.2;

/* [Silicone buttons] */
button_width = 12.5;    // square
button_height = 6.5;
pocket_depth = 2.75;
pocket_clearance = 0.4; // total, across the width

/* [Tray] */
width = 348;
overhang = 90;          // in front of the MacBook
cover = 75;             // over the deck
plate = 6;              // thickness over the deck
side_wall = 4;
side_gap = 1.7;         // between the MacBook and the rear posts
post_depth = 17;
vent_y = 10;            // side walls are open from here back to the posts, for the side vents
vent_z = 9;             // height of that opening above the desk

/* [Hidden] */
$fn = 96;
proud = button_height - pocket_depth;     // how far buttons stand out: desk, trackpad and lip gap
underside = deck_height + proud;          // of the plate
top = underside + plate;
pocket = button_width + pocket_clearance;
keepout = trackpad_width/2 + 5;           // half-width kept clear around the trackpad
post_x = mac_width/2 + side_gap;

palm_buttons = [for (s = [-1, 1], x = [keepout + 8, 140], y = [18, 60]) [s*x, y]];
lip_buttons = [-132, -55, 55, 132];
desk_buttons = concat(
    [for (x = [-165, -82, 0, 82, 165]) [x, -79]],
    [for (s = [-1, 1]) [s*165, -13]],
    [for (s = [-1, 1]) [s*166, cover - post_depth/2]]);

assert(plate - pocket_depth >= 2, "pocket too deep for the plate");
assert(cover + 2 <= keys_y, "tray reaches the keys");
assert(keepout + 8 - pocket/2 > keepout, "palm button over the trackpad");
assert(underside - proud >= button_width, "button too tall for the lip");
assert((width + top - proud)/sqrt(2) < 264, "too long for the diagonal of a 270 mm bed");

module block(x0, x1, y0, y1, z0, z1)
    translate([x0, y0, z0]) cube([x1 - x0, y1 - y0, z1 - z0]);

// Plan outline: chamfered at the front, which prints against the bed; rounded at the rear.
module outline() {
    w = width/2; c = 4; r = 5;
    hull() {
        polygon([[-w + c, -overhang], [w - c, -overhang], [w, -overhang + c], [-w, -overhang + c]]);
        for (s = [-1, 1]) translate([s*(w - r), cover - r]) circle(r);
    }
}

// Rear corner post. Its front face slopes at 45 degrees so it prints upright without support.
module post() {
    rise = underside - proud;
    front = cover - post_depth;
    translate([post_x, 0, 0]) rotate([90, 0, 90]) linear_extrude(width/2 - post_x)
        polygon([[front - rise, underside + 0.5], [front - rise, underside],
                 [front, proud], [cover, proud], [cover, underside + 0.5]]);
}

module side() {
    difference() {
        block(width/2 - side_wall, width/2, -proud - 1, cover, proud, underside + 0.5);
        block(width/2 - side_wall - 1, width/2 + 1, vent_y, cover + 1, 0, vent_z);
    }
    post();
}

module body() {
    block(-width/2, width/2, -overhang, cover, underside, top);    // plate
    block(-width/2, width/2, -overhang, -proud, proud, top);       // solid front; its rear face is the lip
    side();
    mirror([1, 0, 0]) side();
}

module pocket_at(x, y, z0, z1)
    translate([x - pocket/2, y - pocket/2, z0]) cube([pocket, pocket, z1 - z0]);

module tray() {
    difference() {
        intersection() {
            body();
            linear_extrude(top + 1) outline();
        }
        for (b = desk_buttons) pocket_at(b[0], b[1], 0, button_height);
        for (b = palm_buttons) pocket_at(b[0], b[1], deck_height, underside + pocket_depth);
        for (x = lip_buttons) block(x - pocket/2, x + pocket/2, -proud - pocket_depth, 0, 0, underside);
    }
}

if (part == "tray") {
    // standing on the front edge, along the bed diagonal
    rotate([0, 0, 45]) translate([0, (top + proud)/2, overhang]) rotate([90, 0, 0]) tray();
} else if (part == "test-strip") {
    // right end of the tray, top face down
    translate([-(122 + width/2)/2, (cover - overhang)/2, top]) rotate([180, 0, 0]) intersection() {
        tray();
        block(122, width/2 + 1, -overhang - 1, cover + 1, 0, top + 1);
    }
} else if (part == "in-use") {
    color("SandyBrown") tray();
    %block(-mac_width/2, mac_width/2, 0, mac_depth, 0, deck_height);
} else {
    assert(false, str("unknown part: ", part));
}
