from pathlib import Path


def resolve_root_files(path):
    path = Path(path)

    if path.is_file():
        return [path]

    if path.is_dir():
        root_files = sorted(path.glob("*.root"))
        if not root_files:
            raise FileNotFoundError(
                f"No ROOT files found in directory: {path}"
            )
        return root_files

    raise FileNotFoundError(f"Input path does not exist: {path}")