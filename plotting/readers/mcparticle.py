"""Stream Monte Carlo particle branches from EDM4hep ROOT files."""

import uproot


def mcparticle_reader(reco_dir, step_size):
    """Yield batches of MC particle identity and four-momentum inputs."""
    expressions = [
        "MCParticles.PDG",
        "MCParticles.generatorStatus",
        "MCParticles.mass",
        "MCParticles.momentum.x",
        "MCParticles.momentum.y",
        "MCParticles.momentum.z"
    ]

    # The ``events`` suffix selects the TTree inside every matching ROOT file.
    for batch in uproot.iterate(f"{reco_dir}/*.root:events", expressions, step_size=step_size, library="ak"):
        yield {
            "pdg": batch["MCParticles.PDG"],
            "generator_status": batch["MCParticles.generatorStatus"],
            "mass": batch["MCParticles.mass"],
            "px": batch["MCParticles.momentum.x"],
            "py": batch["MCParticles.momentum.y"],
            "pz": batch["MCParticles.momentum.z"],
        }
