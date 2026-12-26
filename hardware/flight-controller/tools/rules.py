"""Writes the board's design rules into the KiCad project file (JLCPCB 4 layer, standard price)."""
import json, sys
f = sys.argv[1]; d = json.load(open(f))
net = lambda n, c, w, v=.5: dict(name=n, clearance=c, track_width=w, via_diameter=v, via_drill=.3, diff_pair_width=.2, diff_pair_gap=.15, diff_pair_via_gap=.25, microvia_diameter=.3, microvia_drill=.1,
                                 line_style=0, wire_width=6, bus_width=12, pcb_color='rgba(0, 0, 0, 0.000)', schematic_color='rgba(0, 0, 0, 0.000)', priority=2147483647)
d['net_settings'] = dict(classes=[net('Default', .15, .15)], meta=dict(version=4), net_colors=None, netclass_assignments=None, netclass_patterns=[])
d['board'] = dict(design_settings=dict(
    defaults=dict(silk_line_width=.12, silk_text_size_h=.8, silk_text_size_v=.8, silk_text_thickness=.12),
    rules=dict(min_clearance=.13, min_connection=.0, min_copper_edge_clearance=.3, min_hole_clearance=.2, min_hole_to_hole=.25, min_microvia_diameter=.2, min_microvia_drill=.1, min_resolved_spokes=2,
               min_silk_clearance=0, min_text_height=.7, min_text_thickness=.1, min_through_hole_diameter=.3, min_track_width=.13, min_via_annular_width=.1, min_via_diameter=.5, solder_mask_to_copper_clearance=0, use_height_for_length_calcs=True),
    track_widths=[0, .15, .2, .3, .5], via_dimensions=[dict(diameter=0, drill=0), dict(diameter=.5, drill=.3)]))
json.dump(d, open(f, 'w'), indent=2)
