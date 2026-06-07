import awkward as ak
import numpy as np
import uproot

from plotting.readers.base import resolve_root_files


PT_CONVERSION = 1.5e-3


def iter_track_kinematics(path, step_size="100 MB"):
    expressions = [
        "AllTracks.trackStates_begin",
        "_AllTracks_trackStates.phi",
        "_AllTracks_trackStates.omega",
        "_AllTracks_trackStates.tanLambda",
        "SiTracks_objIdx.index"
    ]

    for root_file in resolve_root_files(path):
        with uproot.open(root_file) as handle:
            tree = handle["events"]

            for arrays in tree.iterate(
                expressions=expressions,
                step_size=step_size,
                library="ak",
            ):
                si_index = arrays["SiTracks_objIdx.index"]
                si_trackstates_begin = arrays["AllTracks.trackStates_begin"][si_index]

                si_state_index = si_trackstates_begin + 1
                phi_radians = arrays["_AllTracks_trackStates.phi"][si_state_index]
                omega = arrays["_AllTracks_trackStates.omega"][si_state_index]
                tan_lambda = arrays["_AllTracks_trackStates.tanLambda"][si_state_index]

                abs_omega = np.abs(omega)

                pt = ak.where(abs_omega > 0, PT_CONVERSION / abs_omega, np.inf)

                theta = np.degrees(np.arctan2(ak.ones_like(tan_lambda), tan_lambda))
                phi = np.degrees(phi_radians)

                # Current TrackBuilder assumes massless tracks
                px = pt * np.cos(phi_radians)
                py = pt * np.sin(phi_radians)
                pz = pt * tan_lambda
                energy = pt * np.sqrt(1.0 + tan_lambda**2)

                yield {
                    "px": px,
                    "py": py,
                    "pz": pz,
                    "theta": theta,
                    "phi": phi,
                    "energy": energy,
                    "pt": pt,
                    "omega": omega,
                    "tan_lambda": tan_lambda,
                }
