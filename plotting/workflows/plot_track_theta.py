import numpy as np
from plotting.selectors.track_selector import TrackSelector
from plotting.observables.theta import ThetaObservable
from plotting.plotters.hist1d import plot_hist1d

def plot_track_theta(root_file, output_dir, filename):
    selector = TrackSelector()
    observable = ThetaObservable()

    tanlambda, _ = selector.load_ip_trackstate_fields(root_file)
    theta = observable.compute_from_tanlambda(tanlambda)

    bins = np.linspace(0.0, np.pi, 51)

    pdf_path, png_path = plot_hist1d(theta, bins, observable.xlabel, "Tracks", "Track Polar-Angle Distribution", output_dir, filename)
    
    print(f"Read track theta values from {root_file}")
    print(f"Number of track entries: {len(theta)}")
    print(f"Saved: {pdf_path}")
    print(f"Saved: {png_path}")
