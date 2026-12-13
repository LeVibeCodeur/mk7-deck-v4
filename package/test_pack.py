"""Temporary profiles and synthetic input only. Never starts the game or Steam."""

from contextlib import redirect_stdout
from io import StringIO
import shutil
from pathlib import Path
import shlex
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pack
import install as m


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


def snapshot(path):
    return {f.relative_to(path): m.digest(f) for f in path.rglob("*") if f.is_file()}


def cci():
    data = bytearray(1024)
    data[256:260] = b"NCSD"
    struct.pack_into("<I", data, 288, 1)
    data[768:772] = b"NCCH"
    data[848:858] = b"CTR-P-AMKP"
    struct.pack_into("<Q", data, 792, 0x0004000000030700)
    return data


ELF = b"\x7fELF\x02\x01\x01" + bytes(9) + b"\x03\0>\0"
OK = ("running recompiled code from /tmp/lib/0004000000030700.so, 100 entry points\n"
      "Completed after 300 frames")
SAVE = "data/user/savedata/0004000000030700/archive.bin"


class Preview(unittest.TestCase):
    def setUp(self):
        def start(cm):
            obj = cm.__enter__()
            self.addCleanup(cm.__exit__, None, None, None)
            return obj

        self.tmp = Path(start(tempfile.TemporaryDirectory()))
        start(redirect_stdout(StringIO()))
        home = self.tmp/"Deck profile"
        self.base = home/"Games/MK7-Deck"
        self.dest = home/"Games/MK7-Deck-V4"
        start(patch.multiple(m, HOME=home, BASE=self.base, DEST=self.dest, FRENCH=False))
        self.steam = home/".local/share/Steam"
        self.vdf = self.steam/"userdata/42/config/shortcuts.vdf"
        with patch.object(m, "NAME", "Another game"):
            self.other = m.extend_vdf(m.VDF_START + m.VDF_END, home/"other")
        write(self.vdf, self.other)
        write(self.base/m.ROM, cci())
        write(self.base/m.SO, ELF)
        write(self.base/SAVE, b"progress")
        write(self.base/"data/settings.toml", b"resolution = 2\n")
        write(self.base/"data/ignored.txt", b"do not copy")
        self.original = snapshot(self.base)
        for name in pack.NOTICES:
            write(self.tmp/name, name.encode())
        for name in pack.MII:
            write(self.tmp/"licenses/mii"/name, name.encode())
        self.launch = write(self.tmp/"launch", ELF + b" ".join(pack.MARKERS[m.BINS[0]]))
        self.engine = write(self.tmp/"engine", ELF + b" ".join(pack.MARKERS[m.BINS[1]]))
        self.archive = self.build("one")
        self.idle = start(patch.object(m, "idle"))
        self.dialog = start(patch.object(m, "dialog", return_value=True))
        self.run = start(patch.object(subprocess, "run", side_effect=self.fake_run))

    def build(self, label):
        return pack.build(self.launch, self.engine, self.tmp/label, source=self.tmp)

    def fake_run(self, args, **kwargs):
        exe, flag, temp = args
        self.assertEqual(flag, "--test")
        self.assertTrue(Path(exe).is_file())
        self.assertEqual(Path(exe).parent.parent, self.base.parent)
        self.assertTrue((Path(temp)/"settings.toml").is_file())
        self.assertFalse((Path(temp)/"user").exists())
        return subprocess.CompletedProcess(args, 0, stdout=OK)

    def install(self, archive=None, steam=True):
        with patch.object(sys, "argv", [str(archive or self.archive)]):
            m.install(steam)

    def test_isolation_and_repeat(self):
        self.install()
        self.assertEqual(snapshot(self.base), self.original)
        self.assertFalse((self.dest/m.ROM).exists())
        self.assertFalse((self.dest/m.SO).exists())
        self.assertFalse((self.dest/"data/ignored.txt").exists())
        self.assertFalse((self.dest/SAVE).samefile(self.base/SAVE))
        self.assertEqual((self.dest/SAVE).read_bytes(), b"progress")
        updated = self.vdf.read_bytes()
        self.assertTrue(updated.startswith(self.other[:-2]))
        rows = m.read_vdf(updated)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[b"1"][b"appname"], m.NAME.encode())
        self.assertEqual(rows[b"1"][b"exe"], ('"'+str(self.dest/"Jouer")+'"').encode())
        self.assertEqual(next(self.vdf.parent.glob("*.bak")).read_bytes(), self.other)
        write(self.dest/SAVE, b"new progress")
        before = snapshot(self.dest)
        self.install()
        self.assertEqual(snapshot(self.dest), before)
        self.assertEqual(self.vdf.read_bytes(), updated)
        self.assertEqual(snapshot(self.base), self.original)

    def test_no_steam(self):
        with patch.object(m, "profile", side_effect=AssertionError):
            self.install(steam=False)
        self.assertEqual(self.vdf.read_bytes(), self.other)
        self.assertTrue((self.dest/"Jouer").exists())

    def test_upgrade_restore(self):
        self.install()
        self.engine.write_bytes(self.engine.read_bytes()+b"new")
        second = self.build("two")
        write(self.dest/SAVE, b"further")
        write(self.dest/"data/rapport-gpu.txt", b"old report")
        before = snapshot(self.dest)
        vdf = self.vdf.read_bytes()
        self.install(second)
        self.assertFalse((self.dest/"data/rapport-gpu.txt").exists())
        self.assertEqual((self.dest/SAVE).read_bytes(), b"further")
        write(self.dest/SAVE, b"final")
        after = snapshot(self.dest)
        self.assertNotEqual(before, after)
        m.restore()
        self.assertEqual(snapshot(self.dest), before)
        self.assertEqual(snapshot(next(self.dest.parent.glob("*-backup-*"))), after)
        self.assertEqual(self.vdf.read_bytes(), vdf)
        self.assertEqual(snapshot(self.base), self.original)

    def test_archive_contents_repeatability(self):
        with zipfile.ZipFile(self.archive) as z:
            self.assertEqual(z.read("__main__.py"), (HERE/"install.py").read_bytes())
            self.assertEqual(set(z.namelist()), {"__main__.py", "manifest.json", "bin/Jouer", "bin/app/mario-kart-7"})
            self.assertEqual(m.metadata(z)["files"][m.BINS[1]], m.digest(self.engine))
        self.assertEqual(self.archive.read_bytes(), self.build("two").read_bytes())
        self.assertEqual({p.name for p in self.archive.parent.iterdir()},
                         set(pack.NOTICES) | {"licenses", "README.md", "installer.pyz", "Install MK7 Deck V4.desktop", "Export MK7 report.desktop"})
        with self.assertRaises(FileExistsError):
            self.build("one")
        self.engine.write_bytes(ELF)
        with self.assertRaises(ValueError):
            self.build("three")

    def test_wrong_region(self):
        write(self.base/m.ROM, bytes(cci()).replace(b"AMKP", b"AMKE"))
        with self.assertRaises(RuntimeError):
            self.install()
        self.assertFalse(self.run.called)
        self.assertFalse(self.dest.exists())

    def test_non_elf(self):
        write(self.base/m.SO, b"invalid")
        with self.assertRaises(RuntimeError):
            self.install()
        self.assertFalse(self.run.called)

    def test_cancel(self):
        self.dialog.return_value = False
        self.install()
        self.assertFalse(self.run.called)
        self.assertFalse(self.dest.exists())
        self.assertEqual(self.vdf.read_bytes(), self.other)

    def test_defaults(self):
        (self.base/"data/settings.toml").unlink()
        m.FRENCH = True
        self.install()
        config = (self.dest/"data/settings.toml").read_text("utf8")
        self.assertIn('language = "french"', config)
        self.assertIn('resolution = 3', config)
        self.assertIn('renderer = "vulkan"', config)

    def test_steam_ambiguous(self):
        second = self.steam/"userdata/43/config"
        second.mkdir(parents=True)
        with self.assertRaises(RuntimeError):
            self.install()
        self.assertFalse(self.dest.exists())
        write(self.steam/"config/loginusers.vdf",
              b'"users"\n{\n"76561197960265770"\n{\n"MostRecent" "1"\n}\n}\n')
        self.install()
        self.assertEqual(len(m.read_vdf(self.vdf.read_bytes())), 2)
        self.assertFalse((second/"shortcuts.vdf").exists())

    def test_unknown_vdf(self):
        self.vdf.write_bytes(b"bad")
        with self.assertRaises(RuntimeError):
            self.install()
        self.assertFalse(self.dest.exists())
        self.assertEqual(self.vdf.read_bytes(), b"bad")

    def test_steam_restarted(self):
        self.idle.side_effect = RuntimeError("restart")
        with self.assertRaises(RuntimeError):
            m.register(self.vdf, self.dest)
        self.assertEqual(self.vdf.read_bytes(), self.other)

    def test_no_launch(self):
        self.run.side_effect = None
        self.run.return_value = subprocess.CompletedProcess([], 1, stdout="failure")
        with self.assertRaises(RuntimeError):
            self.install()
        self.assertFalse(self.dest.exists())
        self.assertEqual(self.vdf.read_bytes(), self.other)

    def test_stale_module(self):
        with self.assertRaises(RuntimeError):
            m.validate_output(0, OK+"\n2 functions changed since the game was recompiled")

    def test_unknown_directory(self):
        write(self.dest/"unknown", b"keep")
        before = snapshot(self.dest)
        with self.assertRaises((FileNotFoundError, RuntimeError)):
            self.install()
        self.assertEqual(snapshot(self.dest), before)

    def test_tampered_install(self):
        self.install()
        write(self.dest/"Jouer", b"changed")
        before = snapshot(self.dest)
        with self.assertRaises(RuntimeError):
            self.install()
        self.assertEqual(snapshot(self.dest), before)

    def test_symlink(self):
        real = Path.is_symlink
        with patch.object(Path, "is_symlink", lambda p: p == self.base/SAVE or real(p)):
            with self.assertRaises(RuntimeError):
                self.install()
        self.assertFalse(self.dest.exists())

    def test_swap_failure(self):
        self.install()
        before = snapshot(self.dest)
        real = Path.rename
        self.engine.write_bytes(self.engine.read_bytes()+b"new")
        second = self.build("two")

        def fail(p, target):
            if p.name.startswith(".mk7-v4-") and target == self.dest:
                raise OSError("rename failed")
            return real(p, target)

        with patch.object(Path, "rename", fail):
            with self.assertRaises(OSError):
                self.install(second)
        self.assertEqual(snapshot(self.dest), before)

    def test_desktop(self):
        for export in (False, True):
            path = self.archive.parent / pack.desktop(export)[0]
            args = shlex.split(next(l[5:] for l in path.read_text("utf8").splitlines() if l.startswith("Exec=")))
            self.assertEqual(args[-1], "%k")
            self.assertEqual("--export" in args[-2], export)
            self.assertIn("installer.pyz", args[-2])

    def test_prepare_fresh(self):
        new = self.tmp/"New home/Games/MK7-Deck"
        seen = []

        def build(args, cwd, env, check):
            self.assertEqual(args[-1], "--prepare")
            self.assertEqual(Path(args[2]).read_bytes(), cci())
            self.assertEqual(Path(env["XDG_DATA_HOME"]), Path(args[4]))
            self.assertTrue(check)
            self.assertEqual(Path(env["XDG_CACHE_HOME"]).parent, cwd)
            write(Path(args[4])/"3dsrecomp/0004000000030700.so", ELF)
            seen.append(True)

        with patch.object(m, "BASE", new), patch.object(subprocess, "run", side_effect=build):
            m.prepare_game(self.archive, self.base/m.ROM)
            m.check_base()
            self.assertEqual(set(snapshot(new)), {Path(m.ROM), Path(m.SO)})
            with self.assertRaises(RuntimeError):
                m.prepare_game(self.archive, self.base/m.ROM)
        self.assertEqual(seen, [True])
        self.assertEqual(snapshot(self.base), self.original)

    def test_prepare_failed_no_partial_profile(self):
        new = self.tmp/"New home/Games/MK7-Deck"
        with patch.object(m, "BASE", new), patch.object(subprocess, "run", side_effect=OSError):
            with self.assertRaises(OSError):
                m.prepare_game(self.archive, self.base/m.ROM)
        self.assertFalse(new.exists())
        self.assertEqual(snapshot(self.base), self.original)

    def test_export(self):
        self.install()
        with patch.object(shutil, "which", return_value=None):
            data = b"MK7 Deck 1.2.3 v4  A=V4\n"
            write(self.dest/"data/rapport-gpu.txt", data)
            m.export_report()
        self.assertEqual(next(m.HOME.glob("MK7-Deck-V4-*.txt")).read_bytes(), data)


if __name__ == "__main__":
    unittest.main(verbosity=2)
