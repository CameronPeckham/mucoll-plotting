import numpy as np
from plotting.selectors.mcparticle_selector import MCParticleSelector
from plotting.observables.theta import ThetaObservable
from plotting.plotters.hist1d import plot_hist1d

def plot_mcparticle_theta(root_file, output_dir, filename):
    selector = MCParticleSelector()
    observable = ThetaObservable()

    px_all, py_all, pz_all, status = selector.load_momentum(root_file)
    mask = status == 1
    theta = observable.compute_from_px_py_pz(px_all[mask], py_all[mask], pz_all[mask])
    
    bins = np.linspace(0.0, np.pi, 51)
    
    pdf_path, png_path = plot_hist1d(theta, bins, observable.xlabel, "MCParticles", "MCParticle Polar-Angle Distribution", output_dir, filename)
    
    print(f"Read MCParticle theta values from {root_file}")
    print(f"Number of MCParticle entries: {len(theta)}")
    print(f"Saved: {pdf_path}")
    print(f"Saved: {png_path}")
