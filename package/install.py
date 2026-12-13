"""Install the public V4 preview locally in a separate Steam Deck profile."""

import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import stat
import struct
import subprocess
import sys
import tempfile
import time
import zipfile
import zlib

NAME = "Mario Kart 7 - Deck V4"
REVISION = 4
COVER = "MK7-Deck-V4-public"
HOME = Path.home()
BASE = HOME / "Games/MK7-Deck"
DEST = HOME / "Games/MK7-Deck-V4"
MARKER = ".mk7-public.json"
RESTORE = ".mk7-restore.json"
BINS = ("Jouer", "app/mario-kart-7")
ROM = "games/MK7.cci"
SO = "lib/0004000000030700.so"
VDF_START = b"\x00shortcuts\x00"
VDF_END = b"\x08\x08"
FRENCH = (os.getenv("LC_ALL") or os.getenv("LC_MESSAGES") or os.getenv("LANG") or "").lower().startswith("fr")


def tr(en, fr):
    return fr if FRENCH else en


def check(ok, why):
    if not ok:
        raise RuntimeError(why)


def dialog(text, ask=False):
    print(text, flush=True)
    if shutil.which("kdialog"):
        return subprocess.run(["kdialog", "--title", NAME, "--yesno" if ask else "--msgbox", text]).returncode == 0
    if shutil.which("zenity"):
        mode = "--question" if ask else "--info"
        return subprocess.run(["zenity", "--title="+NAME, mode, "--no-markup", "--text="+text]).returncode == 0
    if ask and sys.stdin.isatty():
        return input(tr("[y/N] ", "[o/N] ")).strip().lower() in ("o", "oui", "y", "yes")
    return False


def idle(steam=False):
    for path in Path("/proc").glob("[0-9]*/comm"):
        try:
            if path.stat().st_uid != os.getuid():
                continue
            name = path.read_text().strip()
        except (OSError, UnicodeError):
            continue
        if name in ("mario-kart-7", "mario-kart-7.ex", "Jouer"):
            raise RuntimeError(tr("Close Mario Kart 7 first.", "Ferme Mario Kart 7 avant de continuer."))
        if steam and name in ("steam", "steamwebhelper"):
            raise RuntimeError(tr("Exit Steam from its menu and try again, or use --no-steam.",
                                  "Quitte Steam via son menu puis réessaie, ou utilise --no-steam."))


def plain(p, directory=False):
    check(not p.is_symlink() and (p.is_dir() if directory else p.is_file()),
          tr("Missing or linked path", "Chemin absent ou lié") + "\n" + str(p))
    return p


def within(root, name):
    p = plain(root, True)
    for part in Path(name).parts[:-1]:
        p = plain(p / part, True)
    return plain(root / name)


def digest(path):
    sha = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(2**20), b""):
            sha.update(chunk)
    return [path.stat().st_size, sha.hexdigest()]


def check_elf(path):
    with path.open("rb") as f:
        head = f.read(20)
    check(head[:7] == b"\x7fELF\x02\x01\x01" and head[16:18] in (b"\x02\x00", b"\x03\x00") and
          head[18:] == b"\x3e\x00", tr("Expected a Linux x86-64 ELF", "Fichier ELF Linux x86-64 requis") + "\n" + str(path))


def check_game(game):
    with game.open("rb") as f:
        header = f.read(512)
        bad = tr("Expected a European MK7 CCI (CTR-P-AMKP).", "Une image CCI européenne de MK7 (CTR-P-AMKP) est requise.")
        check(header[256:260] == b"NCSD" and len(header) == 512, bad)
        offset = struct.unpack_from("<I", header, 288)[0] * 512
        f.seek(offset)
        part = f.read(512)
        check(part[256:260] == b"NCCH" and part[336:346] == b"CTR-P-AMKP" and
              int.from_bytes(part[280:288], "little") == 0x0004000000030700, bad)


def check_base():
    plain(BASE.parent, True)
    check_game(within(BASE, ROM))
    check_elf(within(BASE, SO))


def copy_file(src, dst):
    plain(src)
    dst.parent.mkdir(parents=True, exist_ok=True)
    with src.open("rb") as f, dst.open("xb") as out:
        shutil.copyfileobj(f, out, 1024*1024)
    check(not dst.samefile(src) and digest(src) == digest(dst),
          tr("Profile changed while copying.", "Le profil a changé durant la copie."))


def copy_profile(src, dst, skip_report=False):
    plain(src, True)
    dst.mkdir(parents=True)
    for p in src.iterdir():
        check(not p.is_symlink(), tr("Unexpected profile link", "Lien inattendu dans le profil")+"\n"+str(p))
        if skip_report and p.name in ("rapport-gpu.txt", "rapport-gpu-precedent.txt"):
            continue
        if p.is_dir():
            copy_profile(p, dst/p.name)
        else:
            copy_file(p, dst/p.name)


def first_profile(stage):
    if (BASE/"data").exists() or (BASE/"data").is_symlink():
        plain(BASE/"data", True)
    cfg = BASE/"data/settings.toml"
    if cfg.exists() or cfg.is_symlink():
        copy_file(cfg, stage/"data/settings.toml")
    else:
        (stage/"data").mkdir()
        defaults = '''language = "LANG"
network_provider = "off"
renderer = "vulkan"
hardware_rasterizer = true
vertex_shading = "auto"
resolution = 3
mods_enabled = false
plugins_3gx_enabled = false
texture_packs = false
frame_interpolation = false
vsync = true
unlocked_fps = false
recompiled = true
scale = 2
layout = "top_only"
orientation = "north"
filter = "smooth"
integer_scale = false
top_shape = "console"
stereo = "off"
volume = 1.0
show_fps = false

[pad]
a = "East"
b = "South"
x = "North"
y = "West"
l = "LeftTrigger"
r = "RightTrigger"
start = "Start"
select = "Select"
up = "DPadUp"
down = "DPadDown"
left = "DPadLeft"
right = "DPadRight"
zl = "LeftTrigger2"
zr = "RightTrigger2"
raw = []
'''
        (stage/"data/settings.toml").write_text(defaults.replace("LANG", tr("english", "french")), "utf-8")
    user = BASE/"data/user"
    if user.exists() or user.is_symlink():
        copy_profile(user, stage/"data/user")


def profile(home):
    roots = (home/".local/share/Steam", home/".steam/steam", home/".steam/root")
    root = next((x.resolve() for x in roots if (x/"userdata").is_dir()), None)
    check(root, tr("Sign into Steam once and try again.",
                   "Ouvre Steam une première fois sur le Deck, connecte-toi puis relance l’installation."))
    users = {
        int(d.name): d/"config" for d in (root/"userdata").iterdir()
        if d.name.isdecimal() and int(d.name) > 0 and (d/"config").is_dir()
    }
    if len(users) == 1:
        return next(iter(users.values()))/"shortcuts.vdf"
    login = root/"config/loginusers.vdf"
    if login.is_file():
        recents = []
        text = login.read_text("utf8", errors="replace")
        for account, block in re.findall(r'"([0-9]{16,18})"\s*\{([^{}]*)\}', text):
            if re.search(r'"MostRecent"\s*"1"', block, re.I):
                recents.append(int(account) & 0xffffffff)
        if len(recents) == 1 and recents[0] in users:
            return users[recents[0]]/"shortcuts.vdf"
    raise RuntimeError(tr("Ambiguous Steam profile. Sign in, exit Steam and retry.",
                          "Profil Steam incertain. Reconnecte-toi au bon compte, quitte Steam et relance l’installation."))


# Parse binary shortcut boundaries without rewriting any existing entry.
def read_vdf(raw):
    problem = tr("Unexpected Steam format. Shortcuts unchanged.",
                 "Format Steam inattendu. Aucun changement dans les raccourcis.")
    check(raw.startswith(VDF_START) and raw.endswith(VDF_END), problem)

    def parse(i, depth):
        check(depth < 10, problem)
        result = {}
        while i < len(raw):
            t = raw[i]
            i += 1
            if t == 8:
                return result, i
            stop = raw.find(b'\x00', i)
            check(stop >= i, problem)
            key = raw[i:stop].lower()
            i = stop+1
            if t == 0:
                v, i = parse(i, depth+1)
            elif t == 1:
                stop = raw.find(b'\x00', i)
                check(stop >= i, problem)
                v = raw[i:stop]
                i = stop+1
            else:
                size = {2: 4, 3: 4, 4: 4, 6: 4, 7: 8, 10: 8}.get(t)
                check(size and i+size <= len(raw), problem)
                v = raw[i:i+size]
                i += size
            if depth == 0:
                check(key.isdigit() and key not in result and t == 0, problem)
            result[key] = v
        raise RuntimeError(problem)

    items, end = parse(len(VDF_START), 0)
    check(end == len(raw)-1, problem)
    return items


def extend_vdf(raw, folder):
    rows = read_vdf(raw)
    target = str(folder/"Jouer")
    exe = '"'+target+'"'
    check(not any(c in target for c in '"\n\r'), tr("Unsupported game path.", "Chemin de jeu incompatible."))
    aid = struct.pack("<I", zlib.crc32(exe.encode()+NAME.encode()) | 0x80000000)
    for row in rows.values():
        if row.get(b"exe", b"").strip(b'"') == target.encode():
            return raw
        check(row.get(b"appid") != aid and row.get(b"appname") != NAME.encode(),
              tr("Shortcut name or ID conflict. Preserving the existing entry.",
                 "Un autre raccourci porte déjà ce nom ou ce numéro. Il a été conservé."))
    key = str(max((int(k) for k in rows), default=-1)+1).encode()
    entry = b"\x00"+key+b"\x00\x02appid\x00"+aid
    fields = {
        "AppName": NAME, "Exe": exe, "StartDir": '"'+str(folder)+'"',
        "icon": "", "ShortcutPath": "", "LaunchOptions": "",
        "IsHidden": 0, "AllowDesktopConfig": 1, "AllowOverlay": 1,
        "OpenVR": 0, "Devkit": 0, "DevkitGameID": "", "DevkitOverrideAppID": 0,
        "LastPlayTime": 0, "FlatpakAppID": "",
    }
    for field, value in fields.items():
        string = isinstance(value, str)
        entry += (b"\x01" if string else b"\x02")+field.encode()+b"\0"
        entry += value.encode()+b"\0" if string else struct.pack("<I", value)
    entry += b"\x00tags\x00\x08\x08"
    updated = raw[:-2]+entry+VDF_END
    after = read_vdf(updated)
    check(len(after) == len(rows)+1 and after[key][b'exe'] == exe.encode() and
          all(after[k] == v for k, v in rows.items()),
          tr("Shortcut validation failed.", "Échec du contrôle des raccourcis."))
    return updated


def read_shortcuts(vdf):
    check(not vdf.is_symlink(),
          tr("Unexpected Steam shortcut link.", "Lien de raccourcis Steam inattendu."))
    return plain(vdf).read_bytes() if vdf.exists() else None


def register(vdf, folder):
    old = read_shortcuts(vdf)
    data = extend_vdf(old if old is not None else VDF_START + VDF_END, folder)
    if old == data:
        print(tr("Shortcut already registered.", "Le raccourci existe déjà."))
        return
    if old is not None:
        backup = vdf.with_name("shortcuts.vdf.pre-mk7-v4-"+str(time.time_ns())+".bak")
        with backup.open("xb") as f:
            f.write(old)
            f.flush()
            os.fsync(f.fileno())
        check(backup.read_bytes() == old,
              tr("Could not back up Steam shortcuts.", "Sauvegarde des raccourcis impossible."))
        print(tr("Steam shortcuts backup in ", "Sauvegarde des raccourcis dans ")+str(backup))
    with tempfile.TemporaryDirectory(dir=vdf.parent, prefix=".mk7-v4-") as work:
        tmp = Path(work)/"shortcuts.vdf"
        with tmp.open("xb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        idle(steam=True)
        check(read_shortcuts(vdf) == old,
              tr("Steam shortcuts changed. Exit Steam and try again.",
                 "La liste de raccourcis a changé. Quitte Steam et relance l’installation."))
        os.replace(tmp, vdf)
    check(read_shortcuts(vdf) == data,
          tr("Could not verify shortcut update.", "Impossible de confirmer la mise à jour des raccourcis."))
    print(tr("Steam shortcut added and verified.", "Raccourci Steam enregistré et relu."))


def validate_output(rc, text):
    check(
        rc == 0 and "Completed after 300 frames" in text
        and "fatal errors:" not in text
        and "functions changed since the game was recompiled" not in text
        and re.search(r"running recompiled code from [^\r\n]*0004000000030700\.so, [1-9][0-9]* entry points", text),
        tr("Launch check failed. Verify the EU game and rebuild the module locally. No new shortcut added.",
           "Test de lancement échoué. Vérifie le jeu européen et recompile son module localement. Aucun raccourci ajouté.")
    )


def smoke(folder):
    with tempfile.TemporaryDirectory(prefix=".test-", dir=folder) as temp:
        sandbox = Path(temp)
        shutil.copyfile(folder/"data/settings.toml", sandbox/"settings.toml")
        run = subprocess.run([str(folder/"Jouer"), "--test", temp], cwd=folder,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             timeout=180, encoding="utf-8", errors="replace")
        output = run.stdout
        if (sandbox/"zakuro.log").is_file():
            output += "\n" + (sandbox/"zakuro.log").read_text("utf8", errors="replace")
        validate_output(run.returncode, output)


def manifest(obj):
    check(obj.get("format") == COVER and obj.get("revision") == REVISION and
          set(obj.get("files", {})) == set(BINS),
          tr("Unknown V4 manifest.", "Manifeste V4 non reconnu."))
    return obj


def metadata(z):
    names = z.namelist()
    check(set(names) == {"__main__.py", "manifest.json"} | {"bin/"+f for f in BINS}
          and len(names) == len(set(names)),
          tr("Unexpected archive contents.", "Contenu d’archive inattendu."))
    return manifest(json.loads(z.read("manifest.json")))


def load_existing(dest):
    if not dest.exists() and not dest.is_symlink():
        return None
    plain(dest, True)
    meta = manifest(json.loads(within(dest, MARKER).read_text("utf8")))
    for name in BINS:
        check(digest(within(dest, name)) == meta["files"][name],
              tr("Installed binary changed. Stopping.", "Fichier installé modifié. Arrêt."))
    within(dest, "data/settings.toml")
    return meta


def swap(staged, dest, backup):
    check(not backup.exists() and not backup.is_symlink(),
          tr("Backup path exists.", "Le dossier de secours existe déjà."))
    dest.rename(backup)
    try:
        staged.rename(dest)
    except BaseException:
        backup.rename(dest)
        raise


def snapshot_name():
    return DEST.with_name(DEST.name + "-backup-" + str(time.time_ns()))


def restore():
    idle()
    plain(DEST.parent, True)
    current = load_existing(DEST)
    check(current and (DEST/RESTORE).is_file(),
          tr("No previous public build to restore.", "Aucune version publique précédente à restaurer."))
    link = json.loads(within(DEST, RESTORE).read_text("utf8"))
    name = link.get("backup", "")
    check(re.fullmatch(re.escape(DEST.name)+r"-backup-[0-9]+", name),
          tr("Unknown backup path.", "Chemin de secours non reconnu."))
    prior = DEST.with_name(name)
    previous = load_existing(prior)
    check(previous and previous == link.get("manifest"),
          tr("Backup does not match.", "La sauvegarde ne correspond plus."))
    keep = snapshot_name()
    if not dialog(tr("Restore the previous public build and its progress? Keep current progress in\n",
                     "Restaurer la version publique précédente et sa progression ? Copie actuelle conservée dans\n")
                  + str(keep), ask=True):
        return
    idle()
    check(load_existing(prior) == previous and load_existing(DEST) == current,
          tr("Install changed. Retry.", "Installation modifiée. Réessaie."))
    swap(prior, DEST, keep)
    dialog(tr("Previous build restored.", "Version précédente restaurée."))


def prepare(archive, use_steam):
    check_base()
    old = load_existing(DEST)
    with zipfile.ZipFile(archive) as z:
        meta = metadata(z)
        if old == meta:
            smoke(DEST)
            return
        expected = meta["files"]
        size = sum(expected[name][0] for name in BINS)
        check(shutil.disk_usage(DEST.parent).free > size + 100*1024**2,
              tr("Free some disk space.", "Libère de la place sur le disque."))
        # The launcher looks for the same sibling directory before and after the rename.
        with tempfile.TemporaryDirectory(prefix=".mk7-v4-", dir=DEST.parent) as temp:
            stage = Path(temp)
            for name in BINS:
                info = z.getinfo("bin/"+name)
                check(info.file_size == expected[name][0], tr("Size mismatch.", "Taille incorrecte."))
                path = stage/name
                path.parent.mkdir(parents=True, exist_ok=True)
                with z.open(info) as inp, path.open("xb") as out:
                    shutil.copyfileobj(inp, out, 1024*1024)
                check_elf(path)
                check(digest(path) == expected[name], tr("Invalid package hash.", "Empreinte invalide."))
                path.chmod(0o755)
            if old is None:
                first_profile(stage)
            else:
                copy_profile(DEST/"data", stage/"data", skip_report=True)
                backup = snapshot_name()
                link = {"backup": backup.name, "manifest": old}
                (stage/RESTORE).write_text(json.dumps(link, sort_keys=True), "utf8")
            (stage/MARKER).write_text(json.dumps(meta, sort_keys=True), "utf8")
            idle(steam=use_steam)
            smoke(stage)
            idle(steam=use_steam)
            check(load_existing(DEST) == old, tr("Install changed. Retry.", "Installation modifiée. Réessaie."))
            if old is None:
                stage.rename(DEST)
            else:
                swap(stage, DEST, backup)
                print(tr("Previous build saved in ", "Version précédente conservée dans ") + str(backup))


def export_report():
    idle()
    check(load_existing(DEST), tr("Install the preview first.", "Installe d’abord la préversion."))
    src = within(DEST, "data/rapport-gpu.txt")
    with src.open("rb") as f:
        header = f.readline(256)
    check(header.startswith(b"MK7 Deck 1.2.3 v4 ") and src.stat().st_size < 64*1024**2 and src.stat().st_nlink == 1,
          tr("Not a V4 report.", "Ce fichier ne correspond pas à un rapport V4."))
    target = HOME / ("MK7-Deck-V4-" + time.strftime("%Y%m%d-%H%M%S") + "-" + str(time.time_ns() % 1000000) + ".txt")
    copy_file(src, target)
    if shutil.which("dolphin"):
        with contextlib.suppress(OSError):
            subprocess.Popen(["dolphin", "--select", str(target)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    dialog(tr("Local report saved in\n", "Rapport local enregistré dans\n") + str(target))


def install(use_steam):
    idle(steam=use_steam)
    check_base()
    if use_steam:
        vdf = profile(HOME)
        old = read_shortcuts(vdf)
        extend_vdf(old if old is not None else VDF_START + VDF_END, DEST)
    confirm = tr("Install or verify the V4 preview in ~/Games/MK7-Deck-V4?\n"
                 "Uses separate saves. Existing public V4 progress is kept. "
                 "The 300-frame check runs your local .so module. Only continue if you built it yourself.",
                 "Installer ou vérifier la préversion V4 dans ~/Games/MK7-Deck-V4 ?\n"
                 "Les sauvegardes sont séparées. La progression de la V4 publique est conservée. "
                 "Le test de 300 images exécute ton module .so local. Continue seulement si tu l’as compilé toi-même.")
    if use_steam:
        confirm += tr("\nAdd a non-Steam shortcut if missing.", "\nAjouter un raccourci hors Steam s’il manque.")
    if not dialog(confirm, ask=True):
        return
    idle(steam=use_steam)
    prepare(Path(sys.argv[0]).resolve(), use_steam)
    if use_steam:
        idle(steam=True)
        register(vdf, DEST)
        dialog(tr("Ready. In Gaming Mode open Library → Non-Steam → ",
                  "Prêt. En mode Jeu, ouvre Bibliothèque → Hors Steam → ") + NAME)
    else:
        dialog(tr("Ready. Add this file to Steam manually\n", "Prêt. Ajoute ce fichier manuellement à Steam\n")
               + str(DEST/"Jouer"))


def prepare_game(archive, game):
    """First install only. Build from the user's CCI in an isolated folder."""
    idle()
    check(not BASE.exists() and not BASE.is_symlink(),
          tr("MK7-Deck already exists. Nothing overwritten.", "MK7-Deck existe déjà. Aucun remplacement."))
    check_game(plain(game))
    check(dialog(tr("Create ~/Games/MK7-Deck from your own EU dump? This copies the file and builds "
                    "your module locally. The runtime may download Zig if no compiler is available.",
                    "Créer ~/Games/MK7-Deck avec ta copie européenne ? Le fichier sera copié et le module "
                    "compilé localement. Le moteur peut télécharger Zig si aucun compilateur n’est disponible."),
                 ask=True), tr("Cancelled.", "Annulé."))
    BASE.parent.mkdir(exist_ok=True, parents=True)
    plain(BASE.parent, True)
    check(shutil.disk_usage(BASE.parent).free >= game.stat().st_size + 6*1024**3,
          tr("Allow 6 GiB free in addition to the size of the game image.",
             "Prévois 6 Gio libres en plus de la taille de l’image du jeu."))
    with tempfile.TemporaryDirectory(prefix=".mk7-prepare-", dir=BASE.parent) as temp:
        work = Path(temp)
        base = work/"base"
        engine = work/"mario-kart-7"
        with zipfile.ZipFile(archive) as z:
            meta = metadata(z)
            with z.open("bin/app/mario-kart-7") as src, engine.open("xb") as dst:
                shutil.copyfileobj(src, dst, 1024*1024)
        check_elf(engine)
        check(digest(engine) == meta["files"]["app/mario-kart-7"],
              tr("Invalid package hash.", "Empreinte invalide."))
        engine.chmod(0o700)
        copy_file(game, base/ROM)
        check_game(base/ROM)
        data = work/"data"
        data.mkdir()
        env = os.environ.copy()
        env.update(XDG_CACHE_HOME=str(work/"cache"), XDG_DATA_HOME=str(data),
                   ZIG_GLOBAL_CACHE_DIR=str(work/"zig-cache"), ZIG_LOCAL_CACHE_DIR=str(work/"zig-local"),
                   MARIO_KART_7_SETTINGS_PATH=str(data/"settings.toml"))
        subprocess.run([str(engine), "--game", str(base/ROM), "--data", str(data), "--prepare"],
                       cwd=work, env=env, check=True)
        module = within(data, "3dsrecomp/0004000000030700.so")
        check_elf(module)
        (base/"lib").mkdir()
        module.rename(base/SO)
        check(not BASE.exists() and not BASE.is_symlink(), tr("Destination changed.", "Destination modifiée."))
        base.rename(BASE)
    dialog(tr("Ready. Now run Install MK7 Deck V4.", "Prêt. Lance maintenant Installer MK7 Deck V4."))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--no-steam", action="store_true", help="install without editing shortcuts")
    group.add_argument("--prepare-game", type=Path, metavar="EU.cci", help="build a new base from your own EU CCI")
    group.add_argument("--export", action="store_true", help="copy the latest report to your home directory")
    group.add_argument("--restore", action="store_true", help="restore the previous public build and profile")
    parser.add_argument("--lang", choices=("en", "fr"), help="override interface language")
    opts = parser.parse_args()
    global FRENCH
    if opts.lang:
        FRENCH = opts.lang == "fr"
    check(sys.platform == "linux" and platform.machine() == "x86_64" and os.geteuid() != 0,
          tr("Run in Steam Deck Desktop Mode without sudo.", "Utilise le mode Bureau du Steam Deck sans sudo."))
    import fcntl
    os.umask(0o077)
    fd = os.open(HOME/".mk7-public-installer.lock", os.O_CREAT | os.O_WRONLY | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    with os.fdopen(fd, "wb") as lock:
        check(stat.S_ISREG(os.fstat(fd).st_mode), tr("Invalid lock.", "Verrou invalide."))
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise RuntimeError(tr("Another install is active.", "Une installation est en cours.")) from None
        if opts.prepare_game:
            prepare_game(Path(sys.argv[0]).resolve(), opts.prepare_game)
        elif opts.export:
            export_report()
        elif opts.restore:
            restore()
        else:
            install(not opts.no_steam)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        dialog(str(exc))
        sys.exit(1)
