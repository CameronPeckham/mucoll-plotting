import numpy as np
import uproot

from plotting.readers.base import resolve_root_files


NEUTRINO_PDGS = (12, 14, 16)


def iter_mcparticle_kinematics(path, step_size="100 MB"):
    expressions = [
        "MCParticles.momentum.x",
        "MCParticles.momentum.y",
        "MCParticles.momentum.z",
        "MCParticles.mass",
        "MCParticles.generatorStatus",
        "MCParticles.PDG"
    ]

    for root_file in resolve_root_files(path):
        with uproot.open(root_file) as handle:
            tree = handle["events"]

            for arrays in tree.iterate(
                expressions=expressions,
                step_size=step_size,
                library="ak"
            ):
                px = arrays["MCParticles.momentum.x"]
                py = arrays["MCParticles.momentum.y"]
                pz = arrays["MCParticles.momentum.z"]
                mass = arrays["MCParticles.mass"]
                generator_status = arrays["MCParticles.generatorStatus"]
                pdg = arrays["MCParticles.PDG"]

                abs_pdg = np.abs(pdg)
                mask = (
                    (generator_status == 1)
                    & (abs_pdg != NEUTRINO_PDGS[0])
                    & (abs_pdg != NEUTRINO_PDGS[1])
                    & (abs_pdg != NEUTRINO_PDGS[2])
                )

                px = px[mask]
                py = py[mask]
                pz = pz[mask]
                mass = mass[mask]

                pt = np.sqrt(px**2 + py**2)
                energy = np.sqrt(pt**2 + pz**2 + mass**2)

                theta = np.degrees(np.arctan2(pt, pz))
                phi = np.degrees(np.arctan2(py, px))

                yield {
                    "px": px,
                    "py": py,
                    "pz": pz,
                    "theta": theta,
                    "phi": phi,
                    "energy": energy,
                    "pt": pt
                }
