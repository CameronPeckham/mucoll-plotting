import numpy as np
from plotting.selectors.pfo_selector import PFOSelector
from plotting.observables.thrust import OneMinusThrustObservable
from plotting.plotters.hist1d import plot_hist1d

def plot_pfo_thrust(root_file, output_dir, filename):
    selector = PFOSelector()
    observable = OneMinusThrustObservable()
    
    px, py, pz = selector.load_momentum(root_file)
    values = observable.compute_from_events(px, py, pz)
    
    bins = np.linspace(0.0, 0.5, 51)
   
    pdf_path, png_path = plot_hist1d(values, bins, observable.xlabel, "Events", "Thrust", output_dir, filename, yscale="log")
  
    print(f"Read {len(values)} events from {root_file}")
    print(f"Saved: {pdf_path}")
    print(f"Saved: {png_path}")
