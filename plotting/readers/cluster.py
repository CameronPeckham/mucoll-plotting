import awkward as ak
import numpy as np
import uproot

from plotting.readers.base import resolve_root_files


def iter_cluster_kinematics(path, step_size="100 MB"):
    expressions = [
        "PandoraClusters.position.x",
        "PandoraClusters.position.y",
        "PandoraClusters.position.z",
        "PandoraClusters.energy"
    ]

    for root_file in resolve_root_files(path):
        with uproot.open(root_file) as handle:
            tree = handle["events"]

            for arrays in tree.iterate(
                expressions=expressions,
                step_size=step_size,
                library="ak"
            ):
                x = arrays["PandoraClusters.position.x"]
                y = arrays["PandoraClusters.position.y"]
                z = arrays["PandoraClusters.position.z"]
                energy = arrays["PandoraClusters.energy"]

                r = np.sqrt(x**2 + y**2 + z**2)
                rt = np.sqrt(x**2 + y**2)
                
                theta = np.degrees(np.arctan2(rt, z))
                phi = np.degrees(np.arctan2(y, x))

                # Assuming massless clusters: |p| = E
                valid_r = r > 0
                safe_r = ak.where(valid_r, r, 1.0)
                px = ak.where(valid_r, energy * x / safe_r, 0.0)
                py = ak.where(valid_r, energy * y / safe_r, 0.0)
                pz = ak.where(valid_r, energy * z / safe_r, 0.0)
                
                pt = np.sqrt(px**2 + py**2)

                yield {
                    "px": px,
                    "py": py,
                    "pz": pz,
                    "theta": theta,
                    "phi": phi,
                    "energy": energy,
                    "pt": pt
                }
