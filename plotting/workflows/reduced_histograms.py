from plotting.cache import load_or_reduce


def reduction_parameters(
    theta_cut,
    energy_cut,
    max_track_pt,
    max_track_energy,
    min_visible_energy,
    step_size,
):
    return {
        "theta_cut": theta_cut,
        "energy_cut": energy_cut,
        "max_track_pt": max_track_pt,
        "max_track_energy": max_track_energy,
        "min_visible_energy": min_visible_energy,
        "step_size": step_size,
    }


def cached_reduction(
    *,
    cache_name,
    reducer,
    reducer_version,
    root_file,
    output_dir,
    theta_cut,
    energy_cut,
    max_track_pt,
    config,
    extra_parameters=None,
    extra_reducer_kwargs=None,
):
    step_size = (config or {}).get("step_size", "100 MB")
    max_track_energy = (config or {}).get("max_track_energy")
    min_visible_energy = (config or {}).get("min_visible_energy")
    parameters = reduction_parameters(
        theta_cut,
        energy_cut,
        max_track_pt,
        max_track_energy,
        min_visible_energy,
        step_size,
    )
    parameters.update(extra_parameters or {})
    reducer_kwargs = {
        "input_path": root_file,
        "theta_cut": theta_cut,
        "energy_cut": energy_cut,
        "max_track_pt": max_track_pt,
        "max_track_energy": max_track_energy,
        "min_visible_energy": min_visible_energy,
        "step_size": step_size,
    }
    reducer_kwargs.update(extra_reducer_kwargs or {})

    return load_or_reduce(
        cache_name=cache_name,
        input_path=root_file,
        output_dir=output_dir,
        parameters=parameters,
        reducer_version=reducer_version,
        config=config,
        reduce=lambda: reducer(**reducer_kwargs),
    )
