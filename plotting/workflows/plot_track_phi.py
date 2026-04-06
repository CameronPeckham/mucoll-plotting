import numpy as np
from plotting.selectors.track_selector import TrackSelector
from plotting.observables.phi import PhiObservable
from plotting.plotters.hist1d import plot_hist1d

def plot_track_phi(root_file, output_dir, filename):
    selector = TrackSelector()
    observable = PhiObservable()

    _, phi_values = selector.load_ip_trackstate_fields(root_file)
    phi = observable.compute_from_values(phi_values)

    bins = np.linspace(-np.pi, np.pi, 51)

    pdf_path, png_path = plot_hist1d(phi, bins, r"Azimuthal-Angle $\phi$ [rad]", "Tracks", "Track Azimuthal-Angle Distribution", output_dir, filename)
    
    print(f"Read track phi values from {root_file}")
    print(f"Number of track entries: {len(phi)}")
    print(f"Saved: {pdf_path}")
    print(f"Saved: {png_path}")
