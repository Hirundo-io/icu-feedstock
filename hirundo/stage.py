"""Stage the built archives as a static Conda channel with provenance.

Reads hirundo/release.json and one directory per subdir holding the build's
output folder (the archives and the repodata.json the build tool wrote).
"""

import argparse
import hashlib
import json
import os
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dist", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    release = json.loads((HERE / "release.json").read_text())
    name, version, number = release["package"], release["version"], release["build_number"]
    server, repository, run_id = (os.environ[k] for k in ("GITHUB_SERVER_URL", "GITHUB_REPOSITORY", "GITHUB_RUN_ID"))
    commit = os.environ["GITHUB_SHA"]

    args.out.mkdir(parents=True)
    (args.out / "noarch").mkdir()
    empty = {"info": {"subdir": "noarch"}, "packages": {}, "packages.conda": {}, "repodata_version": 1}
    (args.out / "noarch" / "repodata.json").write_text(json.dumps(empty, indent=2) + "\n")

    sums, archives = [], []
    for subdir in sorted(release["configs"]):
        built = args.dist / subdir
        (archive,) = built.glob(f"{name}-{version}-*_{number}.conda")
        record = json.loads((built / "repodata.json").read_text())["packages.conda"][archive.name]
        digest = sha256(archive)
        assert record["sha256"] == digest and record["size"] == archive.stat().st_size, archive
        assert (record["name"], record["version"], record["build_number"], record["subdir"]) == (name, version, number, subdir)
        (args.out / subdir).mkdir()
        shutil.copy2(archive, args.out / subdir / archive.name)
        index = {"info": {"subdir": subdir}, "packages": {}, "packages.conda": {archive.name: record}, "repodata_version": 1}
        (args.out / subdir / "repodata.json").write_text(json.dumps(index, indent=2, sort_keys=True) + "\n")
        sums.append(f"{digest}  {subdir}/{archive.name}")
        archives.append({"archive": f"{subdir}/{archive.name}", "sha256": digest, "config": release["configs"][subdir]})

    (args.out / "SHA256SUMS").write_text("\n".join(sums) + "\n")
    provenance = {
        "archives": archives,
        "build_run": f"{server}/{repository}/actions/runs/{run_id}",
        "fixes": release["fixes"],
        "patches": [patch | {"sha256": sha256(ROOT / patch["file"])} for patch in release["patches"]],
        "recipe": f"{server}/{repository}/tree/{commit}",
        "source": release["source"],
    }
    (args.out / "provenance.json").write_text(json.dumps(provenance, indent=2, sort_keys=True) + "\n")
    shutil.copy2(HERE / "PACKAGE_README.md", args.out / "README.md")
    shutil.copy2(ROOT / "LICENSE.txt", args.out / "LICENSE.txt")


if __name__ == "__main__":
    main()
