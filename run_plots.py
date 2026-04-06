import argparse
import yaml

from plotting.workflows.plot_cluster_multiplicity import plot_cluster_multiplicity
from plotting.workflows.plot_cluster_phi import plot_cluster_phi
from plotting.workflows.plot_cluster_theta import plot_cluster_theta
from plotting.workflows.plot_mcparticle_multiplicity import plot_mcparticle_multiplicity
from plotting.workflows.plot_mcparticle_phi import plot_mcparticle_phi
from plotting.workflows.plot_mcparticle_theta import plot_mcparticle_theta
from plotting.workflows.plot_mcparticle_thrust import plot_mcparticle_thrust
from plotting.workflows.plot_pfo_multiplicity import plot_pfo_multiplicity
from plotting.workflows.plot_pfo_phi import plot_pfo_phi
from plotting.workflows.plot_pfo_theta import plot_pfo_theta
from plotting.workflows.plot_pfo_thrust import plot_pfo_thrust
from plotting.workflows.plot_pfo_vs_mcparticle_thrust import plot_pfo_vs_mcparticle_thrust
from plotting.workflows.plot_track_multiplicity import plot_track_multiplicity
from plotting.workflows.plot_track_phi import plot_track_phi
from plotting.workflows.plot_track_theta import plot_track_theta

PLOT_REGISTRY = {
    "cluster_multiplicity": plot_cluster_multiplicity,
    "cluster_phi": plot_cluster_phi,
    "cluster_theta": plot_cluster_theta,
    "mcparticle_multiplicity": plot_mcparticle_multiplicity,
    "mcparticle_phi": plot_mcparticle_phi,
    "mcparticle_theta": plot_mcparticle_theta,
    "mcparticle_thrust": plot_mcparticle_thrust,
    "pfo_multiplicity": plot_pfo_multiplicity,
    "pfo_phi": plot_pfo_phi,
    "pfo_theta": plot_pfo_theta,
    "pfo_thrust": plot_pfo_thrust,
    "pfo_vs_mcparticle_thrust": plot_pfo_vs_mcparticle_thrust,
    "track_multiplicity": plot_track_multiplicity,
    "track_phi": plot_track_phi,
    "track_theta": plot_track_theta,
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    args = parser.parse_args()

    with open(args.config) as f:
        config = yaml.safe_load(f)

    root_file = config["input_file"]
    output_dir = config["output_dir"]
    job_id = config["job_id"]

    for plot in config["plots"]:
        name = plot["name"]
        filename = f"{name}_{job_id}"
        PLOT_REGISTRY[name](root_file, output_dir, filename)


if __name__ == "__main__":
    main()
