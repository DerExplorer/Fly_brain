"""Sense definitions shared by the benchmark and the live-page builder."""

# key -> (label, selector for flypoke Network.select, Poisson rate Hz)
SENSES = {
    "sugar":   ("Sugar", "cell_sub_class=sugar", 150.0),
    "bitter":  ("Bitter", "cell_sub_class=bitter", 150.0),
    "fruit":   ("Fruit odor", "cell_type=ORN_DM1|ORN_DM4", 100.0),
    "co2":     ("Danger: CO₂", "cell_type=ORN_V", 100.0),
    "looming": ("Danger: looming shadow", "cell_type=LPLC2|LC4", 100.0),
    "touch":   ("Head touch", "cell_type=BM_Ant|BM_Fr|BM_FrOr|BM_Hau|BM_InOc|BM_MaPa|BM_Oc|BM_Or|BM_Vib|BM_Vt_PoOc|BM_dOcci", 100.0),
    "sound":   ("Sound (song)", "cell_type=JO-A1|JO-A2|JO-A3|JO-A5|JO-B1_a|JO-B1_b|JO-B1_c|JO-B2|JO-B3", 100.0),
    "heat":    ("Danger: heat", "cell_sub_class=heating", 150.0),
}
