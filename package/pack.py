"""Build the portable installer from two already-built x86-64 Linux programs."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import sys
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import install

MII = ("COPYING", "README.md")
NOTICES = ("LICENSE", "LICENSE-MIT", "THIRD_PARTY_NOTICES.md", "NOTICE.md")
MARKERS = {
    "Jouer": (b"MK7_GPU_COPY", b"--recompiled", b"--test", b"MK7_REPORT"),
    "app/mario-kart-7": (b"MK7 Deck 1.2.3 v4", b"MK7_DEPTH_OVERLAP"),
}


def desktop(export=False):
    if export:
        name, local, icon = "Export MK7 report", "Exporter le rapport MK7", "document-export"
    else:
        name, local, icon = "Install MK7 Deck V4", "Installer MK7 Deck V4", "applications-games"
    mode = ",'--export'" if export else ""
    # %k is a separate argument. Do not interpolate a folder name into code or a shell.
    command = (
        "import os,sys,pathlib,urllib.parse as u; k=sys.argv[1]; "
        "p=pathlib.Path(u.unquote(u.urlsplit(k).path) if k.startswith('file:') else k); "
        "p=p.resolve().with_name('installer.pyz'); "
        f"os.execv(sys.executable,[sys.executable,'-I','-B',str(p){mode}])"
    )
    return name+".desktop", f"""[Desktop Entry]
Type=Application
Name={name}
Name[fr]={local}
Exec=/usr/bin/python3 -I -B -c "{command}" %k
Icon={icon}
Terminal=true
StartupNotify=false
Categories=Game;
"""


def write_entry(z, name, data):
    item = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
    item.create_system = 3
    item.external_attr = (stat.S_IFREG | 0o644) << 16
    z.writestr(item, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)


def build(launcher, engine, out, source=HERE.parent):
    if out.exists() or out.is_symlink():
        raise FileExistsError(f"Choose a new output directory: {out}")
    files = dict(zip(install.BINS, (launcher, engine)))
    for name, path in files.items():
        install.check_elf(install.plain(path))
        data = path.read_bytes()
        if not all(token in data for token in MARKERS[name]):
            raise ValueError(f"Input does not look like the Deck V4 program {name}")
    meta = {
        "format": install.COVER,
        "revision": install.REVISION,
        "files": {name: install.digest(path) for name, path in files.items()},
    }

    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as temp:
        stage = Path(temp)/"release"
        stage.mkdir()
        archive = stage/"installer.pyz"
        with zipfile.ZipFile(archive, "x") as z:
            write_entry(z, "__main__.py", (HERE/"install.py").read_bytes())
            write_entry(z, "manifest.json", json.dumps(meta, sort_keys=True).encode())
            for name, path in files.items():
                write_entry(z, "bin/"+name, path.read_bytes())
        with zipfile.ZipFile(archive) as z:
            if install.metadata(z) != meta or z.testzip() is not None:
                raise ValueError("Archive verification failed")
            for name, (_, expected) in meta["files"].items():
                if hashlib.sha256(z.read("bin/"+name)).hexdigest() != expected:
                    raise ValueError(f"Input changed during packaging: {name}")
        for export in (False, True):
            name, content = desktop(export)
            (stage/name).write_bytes(content.encode("utf-8"))
            (stage/name).chmod(0o755)
        for name in NOTICES:
            shutil.copyfile(install.plain(source/name), stage/name)
        mii = stage/"licenses/mii"
        mii.mkdir(parents=True)
        for name in MII:
            shutil.copyfile(install.plain(source/"licenses/mii"/name), mii/name)
        shutil.copyfile(HERE/"README.md", stage/"README.md")
        stage.rename(out)
    print(f"{install.digest(out/'installer.pyz')[1]}  installer.pyz")
    return out/"installer.pyz"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("launcher", type=Path)
    parser.add_argument("engine", type=Path)
    parser.add_argument("--out", type=Path, required=True, help="new directory")
    args = parser.parse_args()
    build(args.launcher, args.engine, args.out)
