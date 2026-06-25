from pathlib import Path

from plotting.reducers.multiplicity import CACHE_VERSION, reduce_multiplicity
from plotting.workflows.reduced_histograms import cached_reduction


def _format_value(value):
    return "None" if value is None else str(value)


def run(root_file, output_dir, job_id, theta_cut, energy_cut, max_track_pt=None, config=None):
    max_track_energy = (config or {}).get("max_track_energy")
    min_visible_energy = (config or {}).get("min_visible_energy")
    result = cached_reduction(
        cache_name="object_summary",
        reducer=reduce_multiplicity,
        reducer_version=CACHE_VERSION,
        root_file=root_file,
        output_dir=output_dir,
        theta_cut=theta_cut,
        energy_cut=energy_cut,
        max_track_pt=max_track_pt,
        config=config,
    )
    summary = result["summary"]
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    lines = [
        f"# {job_id}",
        "",
        "## Dataset",
        "",
        f"- Job ID: {job_id}",
        f"- ROOT files: {summary['root_files']}",
        f"- Events: {summary['events']}",
        "",
        "## Cuts",
        "",
        f"- Polar angle cut: {_format_value(theta_cut)} degrees",
        f"- Energy cut: {_format_value(energy_cut)} GeV",
        f"- Minimum total reconstructed energy (E_sum): > {_format_value(min_visible_energy)} GeV",
        f"- Track maximum pT: {_format_value(max_track_pt)} GeV",
        f"- Track maximum energy: {_format_value(max_track_energy)} GeV",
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

    for label, counts in summary["object_counts"].items():
        lines.append(
            f"| {label} | {counts['events']} | {counts['objects']} | "
            f"{counts['nonempty_events']} | {counts['average']:.3f} |"
        )

    lines.append("")
    (output_dir / "README.md").write_text("\n".join(lines), encoding="utf-8")
