def resolve_xlabel(observable, selector):
    xlabel = getattr(observable, "xlabel", None)
    return xlabel(selector) if callable(xlabel) else xlabel
