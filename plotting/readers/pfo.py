import numpy as np
import uproot

from plotting.readers.base import resolve_root_files


def iter_pfo_kinematics(path, step_size="100 MB"):
    expressions = [
        "PandoraPFOs.momentum.x",
        "PandoraPFOs.momentum.y",
        "PandoraPFOs.momentum.z",
        "PandoraPFOs.energy"
    ]

    for root_file in resolve_root_files(path):
        with uproot.open(root_file) as handle:
            tree = handle["events"]

            for arrays in tree.iterate(
                expressions=expressions,
                step_size=step_size,
                library="ak"
            ):
                px = arrays["PandoraPFOs.momentum.x"]
                py = arrays["PandoraPFOs.momentum.y"]
                pz = arrays["PandoraPFOs.momentum.z"]
                energy = arrays["PandoraPFOs.energy"]

                pt = np.sqrt(px**2 + py**2)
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
