import numpy as np
from plotting.selectors.pfo_selector import PFOSelector
from plotting.observables.theta import ThetaObservable
from plotting.plotters.hist1d import plot_hist1d

def plot_pfo_theta(root_file, output_dir, filename):
    selector = PFOSelector()
    
    observable = ThetaObservable()
    px, py, pz = selector.load_momentum(root_file)
    theta = observable.compute_from_px_py_pz(px, py, pz)
    
    bins = np.linspace(0.0, np.pi, 51)
    
    pdf_path, png_path = plot_hist1d(theta, bins, observable.xlabel, "PFOs", "PFO Polar-Angle Distribution", output_dir, filename)
    
    print(f"Read PFO theta values from {root_file}")
    print(f"Number of PFO entries: {len(theta)}")
    print(f"Saved: {pdf_path}")
    print(f"Saved: {png_path}")
