// Battery tray for the arcade joystick (#10364): flat LiPo 606090 underneath, main board
// (100 x 60) and retro add-on board (35 x 60) on top. Draft, not printed yet.
// Fixing: 2 countersunk M3 from below through the case floor into the solid part under the
// add-on board; the boards screw onto the bosses with M3 self-tapping screws (or melt-in nuts).
akku     = [90, 60, 6];   // 606090
luft     = 1;             // clearance around and above the battery
wand     = 2;
platte   = 1.6;           // deck plate between battery and boards
dom_h    = 4;             // room for the THT leads under the boards
dom_d    = 7;
dom_loch = 2.6;           // M3 self-tapping into print
haupt    = [100, 60];
zusatz   = [35, 60];
rand     = 4;             // hole distance from the board edge

lang  = haupt[0] + zusatz[0] + 2 * wand;
breit = haupt[1] + 2 * wand + 2;
tasche = [akku[0] + 2 * luft, akku[1] + 2 * luft, akku[2] + luft];
hoehe = tasche[2] + platte;
bx = wand; by = (breit - haupt[1]) / 2;   // board origin

$fn = 48;
module dom(x, y) translate([x, y, hoehe]) difference() {
    cylinder(h = dom_h, d = dom_d);
    cylinder(h = dom_h + 1, d = dom_loch);
}
difference() {
    cube([lang, breit, hoehe]);
    // battery pocket, open to the floor, with a slot for the cable towards the add-on side
    translate([wand, (breit - tasche[1]) / 2, -1]) cube([tasche[0], tasche[1], tasche[2] + 1]);
    translate([wand + tasche[0] - 1, breit / 2 - 5, -1]) cube([6, 10, 4]);
    // opening in the deck plate under the battery solder pads (main board edge, add-on side)
    translate([bx + 8, by + 23.5, tasche[2] - 1]) cube([12, 12, platte + 2]);
    // floor screws, countersunk from below
    for (y = [breit / 2 - 18, breit / 2 + 18]) translate([bx + haupt[0] + zusatz[0] / 2, y, 0]) {
        translate([0, 0, -1]) cylinder(h = hoehe + 2, d = 3.4);
        translate([0, 0, -0.01]) cylinder(h = 1.8, d1 = 6.5, d2 = 3.2);
    }
}
for (p = [[rand, rand], [haupt[0] - rand, rand], [rand, haupt[1] - rand], [haupt[0] - rand, haupt[1] - rand]])
    dom(bx + p[0], by + p[1]);
for (y = [rand, zusatz[1] - rand]) dom(bx + haupt[0] + zusatz[0] - rand, by + y);
