import numpy as np
from plotting.selectors.mcparticle_selector import MCParticleSelector
from plotting.observables.phi import PhiObservable
from plotting.plotters.hist1d import plot_hist1d

def plot_mcparticle_phi(root_file, output_dir, filename):
    selector = MCParticleSelector()
    observable = PhiObservable()

    px_all, py_all, _, status = selector.load_momentum(root_file)
    mask = status == 1
    phi = observable.compute_from_px_py(px_all[mask], py_all[mask])
    
    bins = np.linspace(-np.pi, np.pi, 51)
    
    pdf_path, png_path = plot_hist1d(phi, bins, observable.xlabel, "MCParticles", "MCParticle Azimuthal-Angle Distribution", output_dir, filename)
    
    print(f"Read MCParticle phi values from {root_file}")
    print(f"Number of MCParticle entries: {len(phi)}")
    print(f"Saved: {pdf_path}")
    print(f"Saved: {png_path}")
