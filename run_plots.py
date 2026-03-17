
import argparse
import yaml

from plotting.plot_track_multiplicity import plot_track_multiplicity
from plotting.plot_cluster_multiplicity import plot_cluster_multiplicity
from plotting.plot_pfo_multiplicity import plot_pfo_multiplicity
from plotting.plot_track_theta import plot_track_theta
from plotting.plot_track_phi import plot_track_phi
from plotting.plot_track_theta_fastjet import plot_track_theta_fastjet

def main():

    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    args = parser.parse_args()

    with open(args.config) as f:
        config = yaml.safe_load(f)

    root_file = config["input_file"]
    output_dir = config["output_dir"]

    for plot in config["plots"]:

        if plot["name"] == "track_multiplicity":
            plot_track_multiplicity(root_file, output_dir, plot["filename"])

        if plot["name"] == "cluster_multiplicity":
            plot_cluster_multiplicity(root_file, output_dir, plot["filename"])

        if plot["name"] == "pfo_multiplicity":
            plot_pfo_multiplicity(root_file, output_dir, plot["filename"])

        if plot["name"] == "track_theta":
            plot_track_theta(root_file, output_dir, plot["filename"])

        if plot["name"] == "track_phi":
            plot_track_phi(root_file, output_dir, plot["filename"])

        if plot["name"] == "track_theta_fastjet":
            plot_track_theta_fastjet(root_file, output_dir, plot["filename"])

if __name__ == "__main__":
    main()
