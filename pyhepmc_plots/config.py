CONFIG = {
    "cpus": 32,
    "samples": [
        {
            "label": "ISR on",
            "input_file": "/users/ccpeckha/data/mucoll/ccpeckha/jobs/s-channel/PROD-027/gen/gen_output_0000.hepmc",
        },
        {
            "label": "ISR off",
            "input_file": "/users/ccpeckha/data/mucoll/ccpeckha/jobs/s-channel/PROD-028/gen/gen_output_0000.hepmc",
        },
    ],
    "output_dir": "/users/ccpeckha/work/mucoll/mucoll-productions/plots/PROD-027_vs_PROD-028/barrel+endcap",
    "cuts": {
        "min_theta": 10,
        "max_theta": 170,
        "min_energy": 1,
        "min_event_energy": 10,
        "remove_neutrinos": True
    },
    "plots": [
        "angular_distributions", 
        "energy_distributions",
        "multiplicity",
        # "event_shapes",
        "event_shapes_parallel",
        ]
}