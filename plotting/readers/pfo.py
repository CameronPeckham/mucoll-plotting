import uproot


def pfo_reader(reco_dir, step_size):
    expressions = [
        "PandoraPFOs.momentum.x",
        "PandoraPFOs.momentum.y",
        "PandoraPFOs.momentum.z",
        "PandoraPFOs.energy"
    ]

    for batch in uproot.iterate(f"{reco_dir}/*.root:events", expressions, step_size=step_size, library="ak"):
        yield {
            "px": batch["PandoraPFOs.momentum.x"],
            "py": batch["PandoraPFOs.momentum.y"],
            "pz": batch["PandoraPFOs.momentum.z"],
            "energy": batch["PandoraPFOs.energy"]
        }