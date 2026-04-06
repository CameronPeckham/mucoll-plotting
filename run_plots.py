import argparse
import yaml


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
        
        if plot["name"] == "cluster_multiplicity":
            from plotting.plot_cluster_multiplicity import plot_cluster_multiplicity
            filename = f'{plot["name"]}_{job_id}'
            plot_cluster_multiplicity(root_file, output_dir, filename)
        
        if plot["name"] == "cluster_phi":
            from plotting.plot_cluster_phi import plot_cluster_phi
            filename = f'{plot["name"]}_{job_id}'
            plot_cluster_phi(root_file, output_dir, filename)

        if plot["name"] == "cluster_theta":
            from plotting.plot_cluster_theta import plot_cluster_theta
            filename = f'{plot["name"]}_{job_id}'
            plot_cluster_theta(root_file, output_dir, filename)


        if plot["name"] == "mcparticle_multiplicity":
            from plotting.plot_mcparticle_multiplicity import plot_mcparticle_multiplicity
            filename = f'{plot["name"]}_{job_id}'
            plot_mcparticle_multiplicity(root_file, output_dir, filename)

        if plot["name"] == "mcparticle_phi":
            from plotting.plot_mcparticle_phi import plot_mcparticle_phi
            filename = f'{plot["name"]}_{job_id}'
            plot_mcparticle_phi(root_file, output_dir, filename)

        if plot["name"] == "mcparticle_theta":
            from plotting.plot_mcparticle_theta import plot_mcparticle_theta
            filename = f'{plot["name"]}_{job_id}'
            plot_mcparticle_theta(root_file, output_dir, filename)

        if plot["name"] == "mcparticle_thrust":
            from plotting.plot_mcparticle_thrust import plot_mcparticle_thrust
            filename = f'{plot["name"]}_{job_id}'
            plot_mcparticle_thrust(root_file, output_dir, filename)


        if plot["name"] == "pfo_multiplicity":
            from plotting.plot_pfo_multiplicity import plot_pfo_multiplicity
            filename = f'{plot["name"]}_{job_id}'
            plot_pfo_multiplicity(root_file, output_dir, filename)

        if plot["name"] == "pfo_phi":
            from plotting.plot_pfo_phi import plot_pfo_phi
            filename = f'{plot["name"]}_{job_id}'
            plot_pfo_phi(root_file, output_dir, filename)

        if plot["name"] == "pfo_theta":
            from plotting.plot_pfo_theta import plot_pfo_theta
            filename = f'{plot["name"]}_{job_id}'
            plot_pfo_theta(root_file, output_dir, filename)

        if plot["name"] == "pfo_thrust":
            from plotting.plot_pfo_thrust import plot_pfo_thrust
            filename = f'{plot["name"]}_{job_id}'
            plot_pfo_thrust(root_file, output_dir, filename)

        if plot["name"] == "pfo_vs_mcparticle_thrust":
            from plotting.plot_pfo_vs_mcparticle_thrust import plot_pfo_vs_mcparticle_thrust
            filename = f'{plot["name"]}_{job_id}'
            plot_pfo_vs_mcparticle_thrust(root_file, output_dir, filename)


        if plot["name"] == "track_multiplicity":
            from plotting.plot_track_multiplicity import plot_track_multiplicity
            filename = f'{plot["name"]}_{job_id}'
            plot_track_multiplicity(root_file, output_dir, filename)

        if plot["name"] == "track_phi":
            from plotting.plot_track_phi import plot_track_phi
            filename = f'{plot["name"]}_{job_id}'
            plot_track_phi(root_file, output_dir, filename)

        if plot["name"] == "track_theta":
            from plotting.plot_track_theta import plot_track_theta
            filename = f'{plot["name"]}_{job_id}'
            plot_track_theta(root_file, output_dir, filename)


if __name__ == "__main__":
    main()