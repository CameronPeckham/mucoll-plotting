import uproot


def cluster_reader(reco_dir, step_size):
    expressions = [
        "PandoraClusters.position.x",
        "PandoraClusters.position.y",
        "PandoraClusters.position.z",
        "PandoraClusters.energy"
    ]

    for batch in uproot.iterate(f"{reco_dir}/*.root:events", expressions, step_size=step_size, library="ak"):
        yield {
            "x": batch["PandoraClusters.position.x"],
            "y": batch["PandoraClusters.position.y"],
            "z": batch["PandoraClusters.position.z"],
            "energy": batch["PandoraClusters.energy"]
        }