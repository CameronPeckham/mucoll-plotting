from pathlib import Path

import awkward as ak
import uproot

from plotting.builders.cluster import ClusterBuilder
from plotting.builders.mcparticle import MCParticleBuilder
from plotting.builders.pfo import PFOBuilder
from plotting.builders.track import TrackBuilder


def _resolve_root_files(path):
    path = Path(path)

    if path.is_file():
        return [path]

    if path.is_dir():
        root_files = sorted(path.glob("*.root"))
        if not root_files:
            raise FileNotFoundError(f"No ROOT files found in directory: {path}")
        return root_files

    raise FileNotFoundError(f"Input path does not exist: {path}")


def _count_events(root_files):
    total = 0

    for root_file in root_files:
        with uproot.open(root_file) as handle:
            total += handle["events"].num_entries

    return total


def _count_objects(builder, root_file):
    total_events = 0
    total_objects = 0
    nonempty_events = 0

    for chunk in builder.iter_build(root_file):
        counts = ak.num(chunk["E"], axis=1)
        total_events += len(counts)
        total_objects += int(ak.sum(counts))
        nonempty_events += int(ak.sum(counts > 0))

    average = total_objects / total_events if total_events else 0.0

    return {
        "events": total_events,
        "objects": total_objects,
        "nonempty_events": nonempty_events,
        "average": average,
    }


def _format_value(value):
    return "None" if value is None else str(value)


def run(root_file, output_dir, job_id, theta_cut, energy_cut, max_track_pt=None, config=None):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    root_files = _resolve_root_files(root_file)
    event_count = _count_events(root_files)

    builders = {
        "MC particle": MCParticleBuilder(theta_cut=theta_cut, energy_cut=energy_cut),
        "Track": TrackBuilder(
            theta_cut=theta_cut,
            energy_cut=energy_cut,
            max_pt=max_track_pt,
        ),
        "Cluster": ClusterBuilder(theta_cut=theta_cut, energy_cut=energy_cut),
        "PFO": PFOBuilder(theta_cut=theta_cut, energy_cut=energy_cut),
    }
    object_counts = {
        label: _count_objects(builder, root_file)
        for label, builder in builders.items()
    }

    readme_path = output_dir / "README.md"

    lines = [
        f"# {job_id}",
        "",
        "## Dataset",
        "",
        f"- Job ID: {job_id}",
        f"- ROOT files: {len(root_files)}",
        f"- Events: {event_count}",
        "",
        "## Cuts",
        "",
        f"- Polar angle cut: {_format_value(theta_cut)} degrees",
        f"- Energy cut: {_format_value(energy_cut)} GeV",
        f"- Track maximum pT: {_format_value(max_track_pt)} GeV",
    ]

    if max_track_pt is not None:
        lines.append(f"- Track minimum |omega|: {1.5e-3 / max_track_pt:.6g}")

    lines.extend(
        [
            "",
            "## Object Counts After Cuts",
            "",
            "| Collection | Events scanned | Total objects | Events with objects | Average objects/event |",
            "| --- | ---: | ---: | ---: | ---: |",
        ]
    )

    for label, counts in object_counts.items():
        lines.append(
            f"| {label} | {counts['events']} | {counts['objects']} | "
            f"{counts['nonempty_events']} | {counts['average']:.3f} |"
        )

    lines.append("")

    readme_path.write_text("\n".join(lines), encoding="utf-8")
