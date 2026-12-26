// Clash test helper (v0.3, v0.4 adds comp_harness, v0.4c: back = tray, front = lid, comp_plugs fixed, it was the undefined comp_leads in v0.4b). Usage: openscad -D 'a="comp_pico"' -D 'b="back"' -o out.stl clash_test.scad
// The result is the intersection of a and b. No output file (empty geometry) means no contact at all.
// A file with zero volume is face contact only. Run clash_test.sh to run every pair.
include <pi_reader_case.scad>
part = "none";
echo_tables = false;
a = "back";
b = "front";
module obj(n) {
  if (n == "back") back();
  else if (n == "front") front();
  else if (n == "bezel") bezel();
  else if (n == "backer") backer();
  else if (n == "screen_pad") screen_pad();
  else if (n == "battery_insert") battery_insert();
  else if (n == "caps") caps_assembled();
  else if (n == "tongue") joint_tongue();
  // clearance probe: the tongue grown by 0.19 on every side (v0.4c: the tongue is on the LID, so this must not touch the TRAY groove walls or floor)
  else if (n == "tongue_grown") intersection() {
      translate([0, 0, z_split - tongue_h - 0.19]) linear_extrude(tongue_h + 0.19) joint_band2d(joint_out + fit - 0.19, joint_out + fit + tongue_t + 0.19);
      linear_extrude(20) joint_ok2d(joint_end_gap - 0.19);
  }
  else if (n == "comp_glass") comp_glass();
  else if (n == "comp_ribbon") comp_ribbon();
  else if (n == "comp_hat") comp_hat();
  else if (n == "comp_cell") comp_cell();
  else if (n == "comp_amigo") comp_amigo();
  else if (n == "comp_max") comp_max();
  else if (n == "comp_pico") comp_pico();
  else if (n == "comp_sd") comp_sd();
  else if (n == "comp_reed") comp_reed();
  else if (n == "comp_mags") comp_mags();
  else if (n == "comp_harness") comp_harness();
  else if (n == "comp_plugs") comp_plugs();
  else if (n == "cover") cover_plate();
  else if (n == "comp_cmags") comp_cmags();
  else if (n == "comp_tact") for (y = btn_y) comp_tact(y);
}
intersection() { obj(a); obj(b); }
