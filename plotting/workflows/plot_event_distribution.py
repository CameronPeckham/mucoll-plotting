from plotting.plotters.hist1d import plot_hist1d
from plotting.workflows import resolve_xlabel


def run(root_file, output_dir, filename, selector, observable, bins, title=None, yscale=None):
    values = observable.compute(selector, root_file)
    xlabel = resolve_xlabel(observable, selector)
    title = title or f"{selector.object_label[:-1] if selector.object_label.endswith('s') else selector.object_label} {observable.name.title()}"
    
    pdf_path, png_path = plot_hist1d(
        values=values,
        bins=bins,
        xlabel=xlabel,
        ylabel="Events",
        title=title,
        output_dir=output_dir,
        filename=filename,
        yscale=yscale,
    )
    
    print(f"Read {len(values)} events from {root_file}")
    print(f"Saved: {pdf_path}")
    print(f"Saved: {png_path}")
