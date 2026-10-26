#!/usr/bin/env python3
"""Create the Zenodo dataset zip from existing split directories."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import tempfile
import zipfile
from pathlib import Path

IMAGE_SUFFIXES = {".png", ".tif", ".tiff"}
SPLITS = ("train", "test", "validation")
ARCHIVE_ROOT = "zf_cht_cell_counter_dataset"


def _load_sources(path: Path) -> dict[str, dict[str, list[str]]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict) or not payload:
        raise ValueError("source configuration must be a non-empty JSON object")
    return payload


def _triplet(image: Path) -> tuple[Path, Path, Path]:
    return image, image.with_suffix(".json"), image.with_name(f"{image.stem}_seg.npy")


def create_archive(sources_file: Path, output: Path) -> tuple[int, str]:
    """Copy existing image triplets into the requested layout and zip them."""
    sources = _load_sources(sources_file)
    copied = 0
    output = output.expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="zf-zenodo-") as temporary:
        archive_root = Path(temporary) / ARCHIVE_ROOT
        for dataset, split_sources in sources.items():
            if not isinstance(split_sources, dict):
                raise ValueError(f"{dataset}: expected an object containing split paths")
            for split in SPLITS:
                destination = archive_root / dataset / split
                destination.mkdir(parents=True)
                directories = split_sources.get(split, [])
                if not isinstance(directories, list):
                    raise ValueError(f"{dataset}/{split}: expected a list of directories")
                for directory_text in directories:
                    directory = Path(directory_text).expanduser()
                    if not directory.is_dir():
                        raise FileNotFoundError(f"source directory does not exist: {directory}")
                    images = sorted(
                        path for path in directory.iterdir()
                        if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES
                    )
                    for image in images:
                        files = _triplet(image)
                        missing = [path for path in files if not path.is_file()]
                        if missing:
                            names = ", ".join(str(path) for path in missing)
                            raise FileNotFoundError(f"missing companion file(s) for {image}: {names}")
                        for source in files:
                            target = destination / source.name
                            if target.exists():
                                raise FileExistsError(
                                    f"duplicate output filename in {dataset}/{split}: {source.name}"
                                )
                            shutil.copy2(source, target)
                        copied += 1

        if copied == 0:
            raise ValueError("no image triplets were found")
        with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for path in sorted(archive_root.rglob("*")):
                if path.is_file():
                    archive.write(path, path.relative_to(archive_root.parent))

    digest = hashlib.sha256(output.read_bytes()).hexdigest()
    output.with_suffix(output.suffix + ".sha256").write_text(
        f"{digest}  {output.name}\n", encoding="utf-8"
    )
    return copied, digest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Copy image/.json/_seg.npy triplets and create a Zenodo zip."
    )
    parser.add_argument("sources", type=Path, help="copy of dataset_sources_template.json")
    parser.add_argument(
        "--output", type=Path, default=Path("zf_cht_cell_counter_dataset.zip")
    )
    args = parser.parse_args(argv)
    count, digest = create_archive(args.sources, args.output)
    print(f"Created {args.output} with {count} image triplet(s)")
    print(f"SHA-256: {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
