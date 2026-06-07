import json
import os
from pathlib import Path
import tempfile

import numpy as np

from plotting.readers.base import resolve_root_files


CACHE_FORMAT_VERSION = 2


def _cache_settings(config):
    cache = (config or {}).get("cache", {})
    if isinstance(cache, bool):
        return {"enabled": cache}
    return cache


def _cache_path(output_dir, cache_name, config):
    settings = _cache_settings(config)
    cache_dir = settings.get("directory")

    if cache_dir is None:
        cache_dir = Path(output_dir) / ".cache"
    else:
        cache_dir = Path(cache_dir)
        if not cache_dir.is_absolute():
            cache_dir = Path(output_dir) / cache_dir

    cache_dir.mkdir(parents=True, exist_ok=True)
    return cache_dir / f"{cache_name}.npz"


def _input_signature(input_path):
    return [
        {
            "path": str(path.resolve()),
            "size": path.stat().st_size,
            "mtime_ns": path.stat().st_mtime_ns,
        }
        for path in resolve_root_files(input_path)
    ]


def _metadata(input_path, parameters, reducer_version):
    return {
        "cache_format_version": CACHE_FORMAT_VERSION,
        "reducer_version": reducer_version,
        "input_files": _input_signature(input_path),
        "parameters": parameters,
    }


def _serialize_result(result):
    arrays = {}

    def encode(value):
        if isinstance(value, np.ndarray):
            key = f"array_{len(arrays)}"
            arrays[key] = value
            return {"type": "array", "key": key}

        if isinstance(value, np.generic):
            value = value.item()

        if isinstance(value, dict):
            return {
                "type": "dict",
                "items": {
                    str(key): encode(item)
                    for key, item in value.items()
                },
            }

        if isinstance(value, (list, tuple)):
            return {
                "type": "list",
                "items": [encode(item) for item in value],
            }

        if value is None or isinstance(value, (bool, int, float, str)):
            return {"type": "scalar", "value": value}

        raise TypeError(f"Unsupported cache value: {type(value).__name__}")

    return encode(result), arrays


def _deserialize_result(archive, manifest):
    node_type = manifest["type"]

    if node_type == "array":
        return archive[manifest["key"]].copy()

    if node_type == "dict":
        return {
            key: _deserialize_result(archive, value)
            for key, value in manifest["items"].items()
        }

    if node_type == "list":
        return [
            _deserialize_result(archive, value)
            for value in manifest["items"]
        ]

    if node_type == "scalar":
        return manifest["value"]

    raise ValueError(f"Unknown cache manifest type: {node_type}")


def _load(cache_path, expected_metadata):
    if not cache_path.is_file():
        return None

    try:
        with np.load(cache_path, allow_pickle=False) as archive:
            metadata = json.loads(str(archive["metadata"]))
            if metadata != expected_metadata:
                return None

            manifest = json.loads(str(archive["manifest"]))
            return _deserialize_result(archive, manifest)
    except (OSError, ValueError, KeyError, json.JSONDecodeError):
        return None


def _save(cache_path, metadata, result):
    manifest, arrays = _serialize_result(result)
    payload = {
        "metadata": np.asarray(json.dumps(metadata, sort_keys=True)),
        "manifest": np.asarray(json.dumps(manifest, sort_keys=True)),
        **arrays,
    }

    file_descriptor, temporary_name = tempfile.mkstemp(
        dir=cache_path.parent,
        prefix=f".{cache_path.stem}-",
        suffix=".npz",
    )
    os.close(file_descriptor)

    try:
        np.savez_compressed(temporary_name, **payload)
        os.replace(temporary_name, cache_path)
    finally:
        if os.path.exists(temporary_name):
            os.unlink(temporary_name)


def load_or_reduce(
    *,
    cache_name,
    input_path,
    output_dir,
    parameters,
    reducer_version,
    reduce,
    config=None,
):
    settings = _cache_settings(config)
    enabled = settings.get("enabled", True)
    refresh = settings.get("refresh", False)

    if not enabled:
        return reduce()

    cache_path = _cache_path(output_dir, cache_name, config)
    metadata = _metadata(input_path, parameters, reducer_version)

    if not refresh:
        cached = _load(cache_path, metadata)
        if cached is not None:
            print(f"Using cache: {cache_path}")
            return cached

    print(f"Building cache: {cache_path}")
    result = reduce()
    _save(cache_path, metadata, result)
    return result
