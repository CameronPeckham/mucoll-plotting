from pathlib import Path
import re

import awkward as ak
import numpy as np


_ROOT_FILE_PATTERN = "reco_output_*.edm4hep.root"
_INDEX_PATTERN = re.compile(r"_(\d+)\.edm4hep\.root$")


def _file_sort_key(path):
    match = _INDEX_PATTERN.search(path.name)
    if match:
        return (0, int(match.group(1)))
    return (1, path.name)


def resolve_root_files(root_path):
    path = Path(root_path).expanduser()
    if path.is_file():
        return [path]

    if path.is_dir():
        files = sorted(path.glob(_ROOT_FILE_PATTERN), key=_file_sort_key)
        if files:
            return files
        raise FileNotFoundError(
            f"No ROOT files matching '{_ROOT_FILE_PATTERN}' found in directory: {path}"
        )

    raise FileNotFoundError(f"ROOT file or directory not found: {path}")


def concatenate_loaded(items):
    if not items:
        raise ValueError("No arrays were loaded")

    first = items[0]
    if isinstance(first, tuple):
        return tuple(concatenate_loaded([item[i] for item in items]) for i in range(len(first)))
    if isinstance(first, np.ndarray):
        return np.concatenate(items, axis=0)
    return ak.concatenate(items, axis=0)


def load_from_root_files(root_path, loader):
    arrays = [loader(root_file) for root_file in resolve_root_files(root_path)]
    return concatenate_loaded(arrays)
