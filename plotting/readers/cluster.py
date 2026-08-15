"""Stream Pandora cluster branches from EDM4hep ROOT files."""

import uproot


def cluster_reader(reco_dir, step_size):
    """Yield batches of cluster positions and energies as Awkward arrays."""
    expressions = [
        "PandoraClusters.position.x",
        "PandoraClusters.position.y",
        "PandoraClusters.position.z",
        "PandoraClusters.energy"
    ]

    # Uproot expands the glob and limits each in-memory batch to step_size.
    for batch in uproot.iterate(f"{reco_dir}/*.root:events", expressions, step_size=step_size, library="ak"):
        yield {
            "x": batch["PandoraClusters.position.x"],
            "y": batch["PandoraClusters.position.y"],
            "z": batch["PandoraClusters.position.z"],
            "energy": batch["PandoraClusters.energy"]
        }
