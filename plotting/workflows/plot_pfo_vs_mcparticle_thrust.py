import numpy as np
from plotting.selectors.pfo_selector import PFOSelector
from plotting.selectors.mcparticle_selector import MCParticleSelector
from plotting.observables.thrust import OneMinusThrustObservable
from plotting.plotters.overlay import plot_overlay_hist1d

def plot_pfo_vs_mcparticle_thrust(root_file, output_dir, filename):
    pfo_selector = PFOSelector()
    mc_selector = MCParticleSelector()
    observable = OneMinusThrustObservable()

    pfo_px, pfo_py, pfo_pz = pfo_selector.load_momentum(root_file)
    mc_px, mc_py, mc_pz, mc_status = mc_selector.load_momentum(root_file)
    
    pfo_values = observable.compute_from_events(pfo_px, pfo_py, pfo_pz)
    mc_values = observable.compute_from_events(mc_px, mc_py, mc_pz, status_all=mc_status, require_status_one=True)
    
    bins = np.linspace(0.0, 0.5, 51)
   
    pdf_path, png_path = plot_overlay_hist1d(pfo_values, mc_values, bins, observable.xlabel, "Events", "PFO vs MCParticle Thrust", "Reco PFO", "Truth MCParticle", output_dir, filename, yscale="log")
   
    print(f"Read {len(pfo_values)} PFO events from {root_file}")
    print(f"Read {len(mc_values)} MCParticle events from {root_file}")
    print(f"Saved: {pdf_path}")
    print(f"Saved: {png_path}")
