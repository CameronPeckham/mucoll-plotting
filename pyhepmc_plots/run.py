from pathlib import Path

import sys

# Support direct execution as well as python -m from the repository root.
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pyhepmc_plots.config import CONFIG

from pyhepmc_plots.plot import angular_distributions
from pyhepmc_plots.plot import energy_distributions
from pyhepmc_plots.plot import event_shapes
from pyhepmc_plots.plot import event_shapes_parallel
from pyhepmc_plots.plot import multiplicity


PLOTS = {
    "angular_distributions": angular_distributions.run,
    "energy_distributions": energy_distributions.run,
    "event_shapes": event_shapes.run,
    "event_shapes_parallel": event_shapes_parallel.run,
    "multiplicity": multiplicity.run
}


def main():

    samples = CONFIG["samples"]
    output_dir = Path(CONFIG["output_dir"])
    output_dir.mkdir(parents=True, exist_ok=True)

    for name in CONFIG["plots"]:
        plot_args = {"cpus": CONFIG["cpus"]} if name == "event_shapes_parallel" else {}
        PLOTS[name](
            samples=samples,
            output_dir=output_dir,
            cuts=CONFIG["cuts"],
            **plot_args,
        )


if __name__ == "__main__":
    main()
