import numpy as np
from plotting.selectors.cluster_selector import ClusterSelector
from plotting.observables.phi import PhiObservable
from plotting.plotters.hist1d import plot_hist1d

def plot_cluster_phi(root_file, output_dir, filename):
    selector = ClusterSelector()
    observable = PhiObservable()

    phi = observable.compute_from_values(selector.load_phi(root_file))

    bins = np.linspace(-np.pi, np.pi, 51)

    pdf_path, png_path = plot_hist1d(
        values=phi,
        bins=bins,
        xlabel=observable.xlabel,
        ylabel="Clusters",
        title="Cluster Azimuthal-Angle Distribution",
        output_dir=output_dir,
        filename=filename,
    )

    print(f"Read cluster phi values from {root_file}")
    print(f"Number of cluster entries: {len(phi)}")
    print(f"Saved: {pdf_path}")
    print(f"Saved: {png_path}")
