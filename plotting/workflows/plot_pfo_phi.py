import numpy as np
from plotting.selectors.pfo_selector import PFOSelector
from plotting.observables.phi import PhiObservable
from plotting.plotters.hist1d import plot_hist1d

def plot_pfo_phi(root_file, output_dir, filename):
    selector = PFOSelector()
    observable = PhiObservable()

    px, py, _ = selector.load_momentum(root_file)
    phi = observable.compute_from_px_py(px, py)
    
    bins = np.linspace(-np.pi, np.pi, 51)
    
    pdf_path, png_path = plot_hist1d(phi, bins, observable.xlabel, "PFOs", "PFO Azimuthal-Angle Distribution", output_dir, filename)
    
    print(f"Read PFO phi values from {root_file}")
    print(f"Number of PFO entries: {len(phi)}")
    print(f"Saved: {pdf_path}")
    print(f"Saved: {png_path}")
