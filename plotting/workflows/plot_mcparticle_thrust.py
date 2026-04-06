import numpy as np
from plotting.selectors.mcparticle_selector import MCParticleSelector
from plotting.observables.thrust import OneMinusThrustObservable
from plotting.plotters.hist1d import plot_hist1d

def plot_mcparticle_thrust(root_file, output_dir, filename):
    selector = MCParticleSelector()
    observable = OneMinusThrustObservable()

    px, py, pz, status = selector.load_momentum(root_file)
    values = observable.compute_from_events(px, py, pz, status_all=status, require_status_one=True)
    
    bins = np.linspace(0.0, 0.5, 51)
    
    pdf_path, png_path = plot_hist1d(values, bins, observable.xlabel, "Events", "MCParticle Thrust", output_dir, filename, yscale="log")
    
    print(f"Read {len(values)} events from {root_file}")
    print(f"Saved: {pdf_path}")
    print(f"Saved: {png_path}")
