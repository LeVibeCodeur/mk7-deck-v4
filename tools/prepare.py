#!/usr/bin/env python3
"""Stage two pinned source trees in a new directory. No game files involved."""
import argparse
import hashlib
import io
from pathlib import Path, PurePosixPath
import shutil
import stat
import subprocess
import tempfile
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = "MK7Recomp-1.2.3"
ENGINE = "b4a17f0189a8217e0a5482149ff7d3e0fd8cadd1"
ABI = "730fbac3b104a904d1a3d2faab8b3c903fad7a09"
DEP = "3dsrecomp-" + ABI
SOURCES = (
    ("base.zip", "https://codeload.github.com/nvd123-YT/MK7Recomp/zip/refs/tags/v1.2.3",
     "ee5a5ac2ec0200af5ed754c8b07f75200feec192a86dfe947134ba11e4c1b02c", ENGINE, UPSTREAM),
    ("dep.zip", "https://codeload.github.com/fearkov/3dsrecomp/zip/" + ABI,
     "0cbfff233919e8bbc50da5791ac2236a1a903b19c9908d89499ec9f0d1e110a8", ABI, DEP),
)
LIMIT = 16 * 1024 * 1024


def fetch(name, url, expected, cache):
    if cache:
        stream = (cache / name).open("rb")
    else:
        stream = urllib.request.urlopen(url, timeout=60)
    with stream:
        raw = stream.read(LIMIT + 1)
    if len(raw) > LIMIT or hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError(f"{name} changed. Check the upstream revision before proceeding.")
    return raw


def extract(raw, revision, folder, staging):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        if z.comment != revision.encode() or sum(f.file_size for f in z.infolist()) > LIMIT:
            raise ValueError("Unexpected revision or unpacked size")
        for entry in z.infolist():
            parts = PurePosixPath(entry.filename).parts
            if (not parts or parts[0] != folder or ".." in parts or "\\" in entry.filename
                    or ":" in entry.filename or stat.S_ISLNK(entry.external_attr >> 16)):
                raise ValueError("Unexpected archive entry")
            if entry.is_dir():
                continue
            if len(parts) < 2:
                raise ValueError("Invalid source layout")
            keep = {"Cargo.lock", "Cargo.toml", "rust-toolchain.toml", "README.md",
                    "LICENSE", "LICENSE-MIT", "THIRD_PARTY_NOTICES.md"}
            keep.update({"crates", "assets"} if folder == UPSTREAM else {"abi", "src", "hints.txt", "docs"})
            if parts[1] not in keep or parts[-1] == "ctr_common.rs":
                continue
            out = staging.joinpath(*parts)
            out.parent.mkdir(parents=True, exist_ok=True)
            with out.open("xb") as dst:
                dst.write(z.read(entry))


def offline_sources(engine):
    """The preview omits the upstream shared identity and disables Pretendo."""
    import re
    core = engine / "crates/zakuro-core/src"
    ui = engine / "crates/zakuro/src"
    service = core / "services/ctr_common.rs"
    service.write_text(
        "//! Local play only. This build has no bundled online identity.\n"
        "pub fn client_identity_pem() -> Vec<u8> { Vec::new() }\n",
        encoding="utf-8", newline="\n")
    for filename, names in [
        ("nex_bootstrap.rs", ["ACCESS_KEY", "FRIENDS_PRUDP_ACCESS_KEY", "LEGACY_ACCESS_KEY"]),
        ("nex_session.rs", ["GUEST_PASSWORD"]),
    ]:
        path = core / filename
        text = path.read_text("utf-8")
        for index, name in enumerate(names):
            # Inert, nonempty sentinels keep unreachable parsers well-defined.
            pattern = rf"(const {name}: &\[u8\] = )[^;\n]+;"
            text, count = re.subn(pattern, rf'\1b"disabled-{index}";', text)
            if count != 1:
                raise ValueError(f"Unexpected constant layout in {filename}")
        # Remove online protocol fixtures, including duplicate credential literals.
        tests = text.index("#[cfg(test)]\nmod tests")
        path.write_text(text[:tests].rstrip() + "\n", encoding="utf-8", newline="\n")
    lib = ui / "lib.rs"
    text = lib.read_text("utf-8")
    for old, new in (("network_provider: settings.network_provider,", "network_provider: zakuro_core::NetworkProvider::Off,"),
                     ("auto_repair_uidhmac: settings.auto_repair_uidhmac,", "auto_repair_uidhmac: false,")):
        if text.count(old) != 1:
            raise ValueError("Unexpected network configuration")
        text = text.replace(old, new)
    lib.write_text(text, encoding="utf-8", newline="\n")
    menu = ui / "menus.rs"
    text = menu.read_text("utf-8")
    start = text.index('                ui.heading("Online");')
    end = text.index('                ui.heading("Sound");', start)
    menu.write_text(text[:start] + '                ui.label("Deck V4 preview: local play only");\n'
                    '                ui.separator();\n' + text[end:], encoding="utf-8", newline="\n")


def prepare(dest, cache=None):
    if dest.exists() or dest.is_symlink():
        raise FileExistsError(f"Choose an unused directory instead of {dest}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        stage = Path(tmp) / "sources"
        for name, url, expected, revision, folder in SOURCES:
            print("Verifying", folder, flush=True)
            extract(fetch(name, url, expected, cache), revision, folder, stage)
        engine = stage / UPSTREAM
        patch = ROOT / "patches/deck-v4.patch"
        for flags in (["--check"], []):
            subprocess.run(["git", "-c", "core.autocrlf=false", "apply", "--no-index",
                            "--whitespace=nowarn", *flags, str(patch)], cwd=engine, check=True)
        core = engine / "crates/zakuro-core"
        # This build does not use or compile the third-party achievement SDK.
        (core / "build.rs").write_text("fn main() {}\n", encoding="utf-8", newline="\n")
        for name in ("achievements.rs", "recomp_achievements.rs"):
            shutil.copyfile(ROOT / "launcher" / name, core / "src" / name)
        offline_sources(engine)
        if dest.exists() or dest.is_symlink():
            raise FileExistsError(dest)
        stage.rename(dest)
    print("Ready", dest / UPSTREAM)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "build/src")
    parser.add_argument("--archives", type=Path, help="directory with verified base.zip and dep.zip")
    a = parser.parse_args()
    prepare(a.out, a.archives)
