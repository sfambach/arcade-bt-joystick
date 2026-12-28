// Compact desk case for the arcade joystick (#10364), variant C "Kompakt-Pult".
// Stick on the right, 6 buttons on the left in a finger arc. Flat top printed upside down
// (default) or a panel tilted about 10 deg with a large round front edge (top_style = "slope"). Electronics (battery tray + main board + add-on board) at the rear left.
// Two parts: top shell and bottom plate, joined with 4 M3 self-tapping screws.
// Render one part with:  openscad -D 'part="top"' -o top.stl gehaeuse-kompakt.scad   (or "bottom")
//
// Sizes measured by Stefan on 2026-12-28 (stick plate, three button types).

part = "assembly";            // "top", "bottom" or "assembly"

// ---- case ----
w        = 190;               // width (X)
layout   = "battery_front";   // "battery_front": boards under the buttons, battery 606090 upright at the front wall,
                              //   190 x 110 x 72 (Stefan 28.12., drawing masszeichnung-gehaeuse-kompakt.png)
                              // "behind": electronics behind the controls, 190 x 190 x 55
                              // "stacked": electronics under the buttons, 190 x 130 x 80 (kept as a variation)
d        = layout == "stacked" ? 130 : layout == "battery_front" ? 110 : 190;               // depth (Y, +Y = rear): controls in front, electronics behind them (Stefan 28.12.)
top_style = "flat";          // "flat" (Stefan 28.12.: easier to print, upside down on the panel) or "slope"
h_flat   = layout == "stacked" ? 80 : layout == "battery_front" ? 72 : 55;                // flat top: 50 mm inside like Stefan's case (button 50, stick 43 + pad), nothing under the controls
h_rear   = top_style == "flat" ? h_flat : 87;   // sloped top: height at the rear
h_front  = top_style == "flat" ? h_flat : 65;   // sloped top: height at the front edge of the panel
chamfer  = 2;                 // flat top: 45 deg chamfer on all top edges (prints on the bed without droop)
front_chamfer = layout == "battery_front" ? 8 : 12;           // flat top: 45 deg wrist chamfer along the front top edge
// why: the longest button reaches button_depth below the panel top; the back row sits over the
// electronics (top about 27 mm above the case bottom), so the case is this high
wall     = 3;
r_rear   = 6;                 // rear top edge
r_front  = 25;                // front top edge (wrist rest)
r_ends   = 8;                 // all edges around the left and right ends

// ---- controls ----
// button types (Stefan 2026-12-28):
//   "mittel" clear screw button with the RGB board (start with this one): hole 28, panel up to 26 mm
//   "gross"  screw button with microswitch: hole 28, 60 mm deep from the panel top, panel up to 26 mm
//   "klein"  snap-in button without thread: hole 30, panel at most 2 mm (thinned from inside)
button_type    = "mittel";
button_hole_d  = button_type == "klein" ? 30 : 28;
button_depth   = 50;          // "mittel": 37 mm (Stefan) + RGB board, XH plug and cable bend.
                              // "gross" (60 mm) only fits with h_rear = 95, h_front = 73
// buttons in a finger arc for the left hand; middle column furthest back
// (front row a little forward so the deepest buttons clear the front edge of the electronics)
ctrl_dy = layout == "stacked" ? 0 : layout == "battery_front" ? -3.5 : -30;
btn_dy  = layout == "battery_front" ? 4 : 0;   // buttons a bit further back: clear of the battery rail               // controls moved to the front, electronics tray behind them
buttons = [for (b = [[-4, 14], [-39, 22], [-73, 18], [-4, -27], [-39, -22], [-73, -25]]) [b[0], b[1] + ctrl_dy + btn_dy]];   // 15 mm wall room for the button nuts
stick_x        = 48.5;          // plate (65 wide) right next to the buttons
stick_y        = 5 + ctrl_dy;
stick_hole_d   = 24;          // shaft + dust washer
// stick mounting plate 65 x 97 mm, turned upright (long side front to back), screwed from below.
// Slotted holes; screw centres 39.5 x 84.5 mm as in standard arcade cases (square holes for
// M4 carriage bolts, 80.5/88.5 x 35/44 inside/outside), the slots of Stefan's stick cover it.
// The stick needs 43 mm below the plate to move.
stick_plate    = [65, 97];
stick_screw_dx = 39.5;
stick_screw_dy = 84.5;
stick_mount    = "below";     // "below": M4 self-tapping from below into blind holes, top stays closed
                              // "carriage": square 4.2 mm holes through, M4 carriage bolts from the top, nuts below
stick_pilot_d  = 3.3;
stick_square   = 4.2;
stick_pad_t    = 2;           // panel thickened to wall + stick_pad_t under the plate for the screws
stick_depth    = 43;

// ---- rear wall openings, from layout/joystick-hauptplatine.kicad_pcb v0.4 ----
// board stack: tray 12.6 mm + 1.6 mm board on the 3 mm floor plate; main board left, add-on right
tray_x    = 0;                // centre of the battery tray (139 x 66) in X, clear of the corner posts
tray_y    = d / 2 - wall - 1 - 33;
usb_x     = tray_x - 29.5;    // J12, 38 mm from the left board edge
power_x   = tray_x - 54.8;    // SW1, 12.7 mm from the left board edge
retro_x   = tray_x + 50;      // add-on board, retro cable
elec_dz   = layout == "battery_front" ? -8 : 0;   // no battery under the boards: board frame 8 mm lower
bat       = [90, 6.5, 60];    // battery 606090 standing at the front wall (battery_front)
// ---- screws ----
post_leg  = 15;               // triangular corner posts (print without supports)
post_h    = h_rear;          // corner posts filled up to the panel (Stefan)
screw_len = 20;               // pilot hole depth
screw_in  = wall + 4.5;       // screw axis from the outer wall
pilot_d   = 2.6;              // M3 self-tapping into PETG
clear_d   = 3.4;
csk_d     = 6.5;
plate_t   = 3;
gap       = 0.3;              // bottom plate play all round
foot_d    = 12.5;

$fn = 64;
s   = (h_rear - h_front) / d;          // panel slope
ang = atan(s);
function z_at(y) = h_front + (y + d / 2) * s;

// side profile in (y, z), drops 20 mm below the floor so the ends stay square at the bottom
module profile(inset) {
    k = sqrt(1 + s * s);
    rr = max(r_rear - inset, 0.01);
    rf = max(r_front - inset, 0.01);
    y0 = -d / 2 + inset; y1 = d / 2 - inset;
    hull() {
        translate([y0, -20]) square([y1 - y0, 1]);
        translate([y1 - rr, h_front + (y1 - rr + d / 2) * s - inset * k - rr * k]) circle(r = rr);
        translate([y0 + rf, h_front + (y0 + rf + d / 2) * s - inset * k - rf * k]) circle(r = rf);
    }
}
module plan(off) offset(r = r_ends - off) square([w - 2 * r_ends, d - 2 * r_ends], center = true);
module flat_body(off) {
    hh = h_flat - off;
    difference() {
        hull() {
            translate([0, 0, -1]) linear_extrude(hh - chamfer + 1) plan(off);
            linear_extrude(hh) offset(delta = -chamfer) plan(off);
        }
        translate([0, -d / 2 + off, hh - front_chamfer]) rotate([45, 0, 0]) translate([-w, -100, 0]) cube([2 * w, 200, 100]);
    }
}
module rounded_body(off) {          // off = how far the surface lies inside the outer skin
    if (top_style == "flat") flat_body(off); else sloped_body(off);
}
module sloped_body(off) {
    core = r_ends;
    minkowski() {
        rotate([90, 0, 90]) linear_extrude(w - 2 * core, center = true) profile(core);
        sphere(r = core - off, $fn = 24);
    }
}
module top() {
    difference() {
        union() {
            difference() {
                intersection() { rounded_body(0); translate([-w, -d, 0]) cube([2 * w, 2 * d, 200]); }
                rounded_body(wall);
                translate([-w, -d, -50]) cube([2 * w, 2 * d, 50 + 0.01]);
            }
            // pad under the stick plate, so the screws from below have 5 mm to bite
            intersection() {
                on_panel(stick_x, stick_y) translate([-(stick_plate[0] + 4) / 2, -(stick_plate[1] + 4) / 2, -wall - stick_pad_t])
                    cube([stick_plate[0] + 4, stick_plate[1] + 4, stick_pad_t + 0.5]);
                rounded_body(0.5);
            }
            // corner posts for the bottom plate screws, 45 deg face so they also print standing on the rear wall
            intersection() {
                for (sx = [-1, 1], sy = [-1, 1])
                    translate([sx * (w / 2 - wall), sy * (d / 2 - wall), wall])
                        linear_extrude(post_h) polygon([[0, 0], [-sx * post_leg, 0], [0, -sy * post_leg]]);
                rounded_body(0.5);
            }
        }
        for (sx = [-1, 1], sy = [-1, 1])
            translate([sx * (w / 2 - screw_in), sy * (d / 2 - screw_in), wall - 1]) cylinder(h = screw_len + 1, d = pilot_d);
        // panel holes square to the panel
        for (b = buttons) on_panel(b[0], b[1]) cylinder(h = 20, d = button_hole_d, center = true);
        on_panel(stick_x, stick_y) cylinder(h = 20, d = stick_hole_d, center = true);
        for (sx = [-1, 1], sy = [-1, 1]) on_panel(stick_x + sx * stick_screw_dx / 2, stick_y + sy * stick_screw_dy / 2)
            if (stick_mount == "carriage") cube([stick_square, stick_square, 30], center = true);
            else translate([0, 0, -wall - stick_pad_t - 1]) cylinder(h = wall + stick_pad_t, d = stick_pilot_d);
        // snap-in buttons need a panel of at most 2 mm
        if (button_type == "klein" && wall > 2)
            for (b = buttons) on_panel(b[0], b[1]) translate([0, 0, -wall - 1]) cylinder(h = wall - 2 + 1, d = 36);
        // rear wall: USB-C, on/off button SW1, retro cable
        rear_cut(-usb_x, 19 + elec_dz, 13, 7.5, 3);
        rear_cut(-power_x, 21 + elec_dz, 7, 7, 1.5);
        rear_cut(-retro_x, 22 + elec_dz, 26, 12, 6);
    }
}
module on_panel(x, y) translate([x, y, z_at(y)]) rotate([ang, 0, 0]) children();
module rear_cut(xr, z, cw, ch, r)   // xr as seen from behind
    translate([-xr, d / 2, z]) rotate([90, 0, 0])
        linear_extrude(4 * wall, center = true)
            hull() for (i = [-1, 1], j = [-1, 1]) translate([i * (cw / 2 - r), j * (ch / 2 - r)]) circle(r = r - 0.001);
module bottom() {
    if (layout == "battery_front") battery_holder();
    difference() {
        linear_extrude(plate_t) offset(r = r_ends - wall - gap) square([w - 2 * (r_ends - gap), d - 2 * (r_ends - gap)], center = true);
        for (sx = [-1, 1], sy = [-1, 1]) translate([sx * (w / 2 - screw_in), sy * (d / 2 - screw_in), 0]) countersink();
        // battery tray (akkurahmen.scad, not mirrored): 2 screws under the add-on board end
        for (dy = [-18, 18]) translate([tray_x + 69.5 - 2 - 17.5, tray_y + dy, 0]) countersink();
        for (sx = [-1, 1], sy = [-1, 1]) translate([sx * (w / 2 - 25), sy * (d / 2 - 18), -0.01]) cylinder(h = 1, d = foot_d);
    }
}
module battery_holder() {           // rail + end stops, battery between rail and front wall
    y0 = -d / 2 + wall + gap;
    translate([-bat[0] / 2 - 1, y0 + bat[1], plate_t]) cube([bat[0] + 2, 2, 12]);
    for (sx = [-1, 1]) translate([sx * (bat[0] / 2 + 1) - 1, y0, plate_t]) cube([2, bat[1] + 2, 12]);
}
module countersink() {
    translate([0, 0, -1]) cylinder(h = plate_t + 2, d = clear_d);
    translate([0, 0, -0.01]) cylinder(h = (csk_d - clear_d) / 2, d1 = csk_d, d2 = clear_d);
}

if (part == "top") top();
else if (part == "bottom") bottom();
else { color("#4a7c59") top(); color("#5c6166") bottom(); }
