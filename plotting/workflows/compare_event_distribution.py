from plotting.plotters.overlay import plot_overlay_hist1d
from plotting.workflows import resolve_xlabel


def run(root_file, output_dir, filename, selector_a, selector_b, observable, bins,
        title=None, yscale=None, label_a=None, label_b=None):
    values_a = observable.compute(selector_a, root_file)
    values_b = observable.compute(selector_b, root_file)
    xlabel = resolve_xlabel(observable, selector_a)
    title = title or f"{selector_a.object_label} vs {selector_b.object_label} {observable.name.title()}"
    label_a = label_a or selector_a.object_label
    label_b = label_b or selector_b.object_label
    
    pdf_path, png_path = plot_overlay_hist1d(
        values_a=values_a,
        values_b=values_b,
        bins=bins,
        xlabel=xlabel,
        ylabel="Events",
        title=title,
        output_dir=output_dir,
        filename=filename,
        label_a=label_a,
        label_b=label_b,
        yscale=yscale,
    )

    print(f"Read {len(values_a)} {selector_a.name} events from {root_file}")
    print(f"Read {len(values_b)} {selector_b.name} events from {root_file}")
    print(f"Saved: {pdf_path}")
    print(f"Saved: {png_path}")
