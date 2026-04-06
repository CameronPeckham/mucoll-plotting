import numpy as np
from plotting.selectors.cluster_selector import ClusterSelector
from plotting.observables.theta import ThetaObservable
from plotting.plotters.hist1d import plot_hist1d

def plot_cluster_theta(root_file, output_dir, filename):
    selector = ClusterSelector()
    observable = ThetaObservable()

    theta = observable.compute_from_values(selector.load_theta(root_file))

    bins = np.linspace(0.0, np.pi, 51)

    pdf_path, png_path = plot_hist1d(
        values=theta,
        bins=bins,
        xlabel=observable.xlabel,
        ylabel="Clusters",
        title="Cluster Polar-Angle Distribution",
        output_dir=output_dir,
        filename=filename,
    )

    print(f"Read cluster theta values from {root_file}")
    print(f"Number of cluster entries: {len(theta)}")
    print(f"Saved: {pdf_path}")
    print(f"Saved: {png_path}")
