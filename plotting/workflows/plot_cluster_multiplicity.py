import numpy as np
from plotting.selectors.cluster_selector import ClusterSelector
from plotting.observables.multiplicity import MultiplicityObservable
from plotting.plotters.hist1d import plot_hist1d

def plot_cluster_multiplicity(root_file, output_dir, filename):
    selector = ClusterSelector()
    observable = MultiplicityObservable()

    counts = observable.compute(selector.load_counts(root_file))
    
    bins = np.arange(0, int(np.max(counts)) + 2, 1)

    pdf_path, png_path = plot_hist1d(
        values=counts,
        bins=bins,
        xlabel="Clusters per event",
        ylabel="Events",
        title="Cluster Multiplicity",
        output_dir=output_dir,
        filename=filename,
    )

    print(f"Read {len(counts)} events from {root_file}")
    print(f"Saved: {pdf_path}")
    print(f"Saved: {png_path}")
