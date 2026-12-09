"""Install the published BRIGHT FAISS vectors used by semantic novelty."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from getpass import getuser
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tarfile
from tempfile import TemporaryDirectory
from urllib.request import urlopen


MODEL = "hanhainebula/reason-embed-qwen3-4b-0928"
REVISION = "3d6370ba43a5f5b805eb8f544e1cf43ce472d702"
REPOSITORY = "castorini/prebuilt-indexes-bright"
FOLDER = "faiss-flat/reason-embed-qwen3-4b-0928"
MEMBERS = {"index", "docid"}


def install(item, root):
    remote_path = item["path"]
    archive = root / Path(remote_path).name
    split = archive.name.split(".")[1].removeprefix("bright-").replace("-", "_")
    destination = root / split
    url = f"https://huggingface.co/datasets/{REPOSITORY}/resolve/{REVISION}/{remote_path}"
    checksum = item["lfs"]["oid"]
    if destination.exists():
        metadata = json.loads((destination / "source.json").read_text())
        if metadata["sha256"] != checksum or not all((destination / name).is_file() for name in MEMBERS):
            raise ValueError(f"Existing index in {destination} does not match the published archive")
        return split

    if not archive.exists() or archive.stat().st_size != item["size"]:
        subprocess.run(["curl", "--fail", "--location", "--silent", "--show-error", "--retry", "4",
                        "--retry-all-errors", "--continue-at", "-", "--connect-timeout", "20",
                        "--max-time", "900", "--output", str(archive), url], check=True)
    digest = hashlib.sha256()
    with archive.open("rb") as stream:
        for chunk in iter(lambda: stream.read(2**20), b""):
            digest.update(chunk)
    if digest.hexdigest() != checksum:
        raise ValueError(f"SHA-256 mismatch for {archive}")

    with TemporaryDirectory(dir=root, prefix=f".{split}.") as staging:
        extracted = Path(staging) / split
        extracted.mkdir()
        written = set()
        with tarfile.open(archive, "r|gz") as tar:
            for member in tar:
                name = Path(member.name).name
                if name in MEMBERS and member.isfile():
                    if name in written:
                        raise ValueError(f"Duplicate {name} in {archive}")
                    with tar.extractfile(member) as src, (extracted / name).open("wb") as dst:
                        shutil.copyfileobj(src, dst, 2**20)
                    written.add(name)
        if written != MEMBERS:
            raise ValueError(f"Expected index and docid in {archive}, got {sorted(written)}")
        metadata = {"model": MODEL, "url": url, "sha256": checksum, "revision": REVISION}
        (extracted / "source.json").write_text(json.dumps(metadata, indent=2) + "\n")
        extracted.rename(destination)
    archive.unlink()
    return split


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    default = Path(f"/scratch-shared/{getuser()}/thinkqe/bright_embeddings") / FOLDER.split("/")[-1]
    parser.add_argument("--output-dir", type=Path, default=default)
    root = parser.parse_args().output_dir
    root.mkdir(parents=True, exist_ok=True)
    tree = f"https://huggingface.co/api/datasets/{REPOSITORY}/tree/{REVISION}/{FOLDER}"
    with urlopen(tree, timeout=30) as response:
        archives = [item for item in json.load(response) if item["path"].endswith(".tar.gz")]
    domains = {
        "biology",
        "earth_science",
        "economics",
        "psychology",
        "robotics",
        "stackoverflow",
        "sustainable_living",
    }

    def get_split(item):
        name = Path(item["path"]).name
        return name.split(".")[1].removeprefix(
            "bright-"
        ).replace("-", "_")

    archives = [
        item for item in archives
        if get_split(item) in domains
    ]

    found = {get_split(item) for item in archives}

    if found != domains or len(archives) != len(domains):
        raise ValueError(
            f"Unexpected archives: {sorted(found)}"
        )

    print(f"Selected archives: {len(archives)}", flush=True)

    for item in archives:
        print(
            f"{get_split(item)}: "
            f"{item['size'] / 1024**3:.2f} GiB",
            flush=True,
        )

    if not archives:
        raise ValueError("No archives listed for the pinned BRIGHT release")
    with ThreadPoolExecutor(max_workers=4) as pool:
        for split in pool.map(partial(install, root=root), archives):
            print(f"{split}: ready in {root / split}", flush=True)


if __name__ == "__main__":
    main()
