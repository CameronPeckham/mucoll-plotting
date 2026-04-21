from .base import ObjectBuilder
import uproot
import awkward as ak
import numpy as np

class TrackBuilder(ObjectBuilder):
    """Build per-event track four-vectors from a ROOT file."""
    
    def _load_four_vectors(self, root_file):
        """Load jagged arrays of track momentum components and energy."""
        with uproot.open(root_file) as f:
            tree = f["events"]

            trackstates_begin = tree["AllTracks.trackStates_begin"].array(library="ak")
            phi = tree["_AllTracks_trackStates.phi"].array(library="ak")
            omega = tree["_AllTracks_trackStates.omega"].array(library="ak")
            tanlambda = tree["_AllTracks_trackStates.tanLambda"].array(library="ak")
            
        idx = trackstates_begin + 1 # for track states interaction point

        phi = phi[idx]
        omega = omega[idx]
        tanlambda = tanlambda[idx]

        # Avoid division by zero, note pt formula
        pt = ak.where(omega != 0, 1.5e-3 / np.abs(omega), 0.0)
        
        px = pt * np.cos(phi)
        py = pt * np.sin(phi)
        pz = pt * tanlambda

        # Massless approximation
        E = np.sqrt(px**2 + py**2 + pz**2)

        return px, py, pz, E