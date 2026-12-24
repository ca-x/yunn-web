import argparse
import hashlib
import stat
import tarfile
import zipfile
from pathlib import Path


def members(path):
    if path.suffix == ".zip":
        with zipfile.ZipFile(path) as archive:
            if archive.testzip() is not None:
                raise ValueError(f"corrupt archive: {path}")
            for item in archive.infolist():
                if not item.file_size or stat.S_ISLNK(item.external_attr >> 16):
                    raise ValueError(f"invalid member: {item.filename}")
                yield item.filename
    else:
        with tarfile.open(path, "r:gz") as archive:
            for item in archive:
                name = item.name.removeprefix("./")
                if item.isdir() and (name == "." or ("-macos-" in path.name and name in {
                    "Yunn.app", "Yunn.app/Contents", "Yunn.app/Contents/MacOS",
                    "Yunn.app/Contents/Resources", "Yunn.app/Contents/_CodeSignature",
                })):
                    continue
                if not item.isfile() or not item.size:
                    raise ValueError(f"invalid member: {item.name}")
                if Path(name).name in {"yunn-client", "yunn-desktop", "yunn-play"} and not item.mode & stat.S_IXUSR:
                    raise ValueError(f"not executable: {name}")
                yield name


def verify(directory, group):
    docs = ["bridge.md", "core.md", "desktop.md", "opus-pure.txt", "symphonia-add-ons.txt",
            "nsh-icon.txt", "nsh-icon-lucide.txt", "dsp.txt", "quickjs.txt"]
    tools = ["yunn-client", "yunn-desktop", "yunn-play"]
    expected = {}
    for arch in ("arm64", "amd64"):
        expected[f"yunn-client-linux-{arch}.tar.gz"] = docs + tools
        expected[f"yunn-client-windows-{arch}.zip"] = docs + [name + ".exe" for name in tools]
        expected[f"yunn-client-macos-{arch}.tar.gz"] = docs + [
            "yunn-client", "yunn-play", "Yunn.app/Contents/Info.plist",
            "Yunn.app/Contents/Resources/Yunn.icns", "Yunn.app/Contents/MacOS/yunn-desktop",
            "Yunn.app/Contents/_CodeSignature/CodeResources",
        ]
    for target in (
        "x86_64-unknown-linux-gnu",
        "aarch64-unknown-linux-gnu",
        "x86_64-pc-windows-msvc",
        "x86_64-apple-darwin",
        "aarch64-apple-darwin",
    ):
        name = "yunn-bridge.exe" if "windows" in target else "yunn-bridge"
        expected[f"yunn-bridge-{target}.tar.gz"] = ["bridge.md", "symphonia-add-ons.txt", name]
    if group != "all":
        expected = {k: v for k, v in expected.items() if k.startswith(f"yunn-{group}-")}
    if {path.name for path in directory.iterdir()} != set(expected):
        raise ValueError("missing or unexpected package")
    checksums = []
    for name, files in sorted(expected.items()):
        path = directory / name
        if path.is_symlink() or sorted(members(path)) != sorted(files):
            raise ValueError(f"unexpected package contents: {name}")
        with path.open("rb") as source:
            digest = hashlib.file_digest(source, "sha256").hexdigest()
        checksums.append(f"{digest}  {name}\n")
    manifest = "BRIDGE-SHA256SUMS" if group == "bridge" else "SHA256SUMS"
    (directory / manifest).write_text("".join(checksums), encoding="ascii")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("--group", choices=["client", "bridge", "all"], default="all")
    args = parser.parse_args()
    verify(args.directory, args.group)
