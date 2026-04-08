import argparse
import yaml

from plotting.selectors.pfo import PFOSelector
from plotting.selectors.mcparticle import MCParticleFinalStateSelector
from plotting.selectors.cluster import ClusterSelector
from plotting.selectors.track import TrackSelector
from plotting.observables.phi import PhiObservable
from plotting.observables.theta import ThetaObservable
from plotting.observables.multiplicity import MultiplicityObservable
from plotting.observables.event_shapes import (
    OneMinusThrustObservable,
    TransverseThrustObservable,
    ThrustMinorObservable,
    SphericityObservable,
    AplanarityObservable,
    TransverseSphericityObservable,
    CParameterObservable,
    DParameterObservable,
)
from plotting.workflows import plot_object_distribution, plot_event_distribution, compare_event_distribution


SELECTORS = {
    "pfo": PFOSelector,
    "mcparticle_final_state": MCParticleFinalStateSelector,
    "cluster": ClusterSelector,
    "track": TrackSelector,
}

OBSERVABLES = {
    "phi": PhiObservable,
    "theta": ThetaObservable,
    "multiplicity": MultiplicityObservable,
    "thrust": OneMinusThrustObservable,
    "transverse_thrust": TransverseThrustObservable,
    "thrust_minor": ThrustMinorObservable,
    "sphericity": SphericityObservable,
    "aplanarity": AplanarityObservable,
    "transverse_sphericity": TransverseSphericityObservable,
    "c_parameter": CParameterObservable,
    "d_parameter": DParameterObservable,
}


def make_selector(name, config=None):
    config = config or {}
    return SELECTORS[name](**config)


def make_observable(name):
    return OBSERVABLES[name]()


def _default_bins(plot_cfg, observable, values=None):
    if "bins" in plot_cfg:
        return plot_cfg["bins"]
    try:
        return observable.default_bins(values)
    except TypeError:
        return observable.default_bins()


def run_object_distribution(root_file, output_dir, job_id, plot_cfg):
    selector = make_selector(plot_cfg["selector"], plot_cfg.get("selector_config"))
    observable = make_observable(plot_cfg["observable"])
    filename = plot_cfg.get("filename", f"{selector.name}_{observable.name}_{job_id}")
    title = plot_cfg.get("title")
    bins = _default_bins(plot_cfg, observable)
    plot_object_distribution.run(root_file, output_dir, filename, selector, observable, bins, title=title)


def run_event_distribution(root_file, output_dir, job_id, plot_cfg):
    selector = make_selector(plot_cfg["selector"], plot_cfg.get("selector_config"))
    observable = make_observable(plot_cfg["observable"])
    values = observable.compute(selector, root_file)
    bins = _default_bins(plot_cfg, observable, values=values)
    filename = plot_cfg.get("filename", f"{selector.name}_{observable.name}_{job_id}")
    title = plot_cfg.get("title")
    yscale = plot_cfg.get("yscale")
    plot_event_distribution.run(root_file, output_dir, filename, selector, observable, bins, title=title, yscale=yscale)


def run_compare_event_distribution(root_file, output_dir, job_id, plot_cfg):
    selector_a = make_selector(plot_cfg["selector_a"], plot_cfg.get("selector_a_config"))
    selector_b = make_selector(plot_cfg["selector_b"], plot_cfg.get("selector_b_config"))
    observable = make_observable(plot_cfg["observable"])
    bins = _default_bins(plot_cfg, observable)
    filename = plot_cfg.get("filename", f"{selector_a.name}_vs_{selector_b.name}_{observable.name}_{job_id}")
    compare_event_distribution.run(
        root_file,
        output_dir,
        filename,
        selector_a,
        selector_b,
        observable,
        bins,
        title=plot_cfg.get("title"),
        yscale=plot_cfg.get("yscale"),
        label_a=plot_cfg.get("label_a"),
        label_b=plot_cfg.get("label_b"),
    )


RUNNERS = {
    "object_distribution": run_object_distribution,
    "event_distribution": run_event_distribution,
    "compare_event_distribution": run_compare_event_distribution,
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
        RUNNERS[plot["name"]](root_file, output_dir, job_id, plot)


if __name__ == "__main__":
    main()
