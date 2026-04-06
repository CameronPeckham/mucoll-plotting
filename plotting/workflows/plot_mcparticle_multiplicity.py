import numpy as np
from plotting.selectors.mcparticle_selector import MCParticleSelector
from plotting.observables.multiplicity import MultiplicityObservable
from plotting.plotters.hist1d import plot_hist1d

def plot_mcparticle_multiplicity(root_file, output_dir, filename):
    selector = MCParticleSelector()
    observable = MultiplicityObservable()

    counts = observable.compute(selector.load_counts(root_file))

    bins = np.arange(0, int(np.max(counts)) + 2, 1)

    pdf_path, png_path = plot_hist1d(counts, bins, "MCParticles per event", "Events", "MCParticle Multiplicity", output_dir, filename)
    
    print(f"Read {len(counts)} events from {root_file}")
    print(f"Saved: {pdf_path}")
    print(f"Saved: {png_path}")
