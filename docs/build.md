# Building MK7 Deck V4

[English](#english) · [Français](#français) · [Validation](#validation)

## English

Use a regular unprivileged user on x86-64 Linux. A desktop Linux system is enough. The build never needs a game, your Steam profile or a Deck. Use a toolchain targeting a glibc version available on the target device. The reference executable imports glibc through 2.34.

Install Git, Python 3.10+, a C/C++ toolchain, CMake, pkg-config, ALSA and udev development headers and Rust with Cargo. The preview used Rust 1.100.1. On Ubuntu with rustup already installed, run the commands below from the repository root. Allow space for Cargo’s registry and release build.

```sh
sudo apt-get install build-essential cmake pkg-config libasound2-dev libudev-dev git python3
rustup toolchain install 1.100.1 --profile minimal
export RUSTUP_TOOLCHAIN=1.100.1
python3 -I -B tools/build.py
```

The script verifies upstream archives before unpacking selected files, applies the patch with Git, then builds locked Rust dependencies, the C launcher and the installer in `build/MK7-Deck-V4/`. Use a new directory with `--out` for another build. `--test` adds the frontend library tests. The GitHub workflow performs lightweight checks on pushes and pull requests. A manually dispatched run also compiles Linux. It does not publish releases or use a game.

**Matching source archive.** Unpack the source ZIP next to the executable release. Inside the extracted source directory use the following command to skip the two upstream downloads.

```sh
python3 -I -B tools/build.py --sources sources
```

The archive includes prepared sources, the patch and the pinned dependency packages for the Linux build. Cargo may still contact the registry for its index and other target metadata. The crates in `dependencies/` are pristine Cargo source archives verified against the staged lockfile. The open-source Mii replacement and its builder are documented under `licenses/mii` and `sources/mii-builder`. Use a trusted source archive only.

### Build details

- Upstream [MK7Recomp 1.2.3](https://github.com/nvd123-YT/MK7Recomp/tree/b4a17f0189a8217e0a5482149ff7d3e0fd8cadd1) and [3dsrecomp](https://github.com/fearkov/3dsrecomp/tree/730fbac3b104a904d1a3d2faab8b3c903fad7a09) are pinned by commit and ZIP SHA-256 in [prepare.py](../tools/prepare.py). Changed archives fail closed. For an existing verified pair pass `--archives DIR` with `base.zip` and `dep.zip`.
- [The patch](../patches/deck-v4.patch) changes four Rust files, two manifests and the lockfile. The pinned recompiler is a sibling directory. The Linux camera feature is disabled. Upstream CI scripts and the separate achievement SDK and catalogue are excluded. The standalone build uses two small Rust replacements under `launcher/` and an empty core build script. The original achievement bridge only activated for the US edition. The preparation step removes the shared credentials and associated online fixtures, disables the Pretendo provider and automatic account repair and replaces the online controls with a local-play notice.
- The reference binary was cross-compiled for x86_64-unknown-linux-gnu from Windows with Rust 1.100.1 and Zig 0.17.0, GNU target glibc 2.35, ALSA and udev, stripped symbols, release optimization, LTO disabled, 12 codegen units and path remapping. The launcher used Zig cc for x86_64-linux-musl, static, -Os, stripped. The provided native build uses the host C compiler. Byte-for-byte identical output is not expected.
- Do not publish the build tree, any game input, generated C, title module, keys, save data or logs. Distribute the matching source and notices alongside any binary. No telemetry service or cloud account is required.

## Français

Utilise Linux x86-64 avec un compte ordinaire. Le jeu et Steam ne sont pas nécessaires pour compiler le moteur. Les commandes de la première section installent les outils sous Ubuntu avec rustup puis lancent la compilation. Vérifie que la version de glibc utilisée pour compiler convient au Deck.

Le script vérifie les empreintes des deux archives d’origine, applique le correctif et construit le moteur, le lanceur et l’installateur. Le résultat se trouve dans `build/MK7-Deck-V4/`. Pour une autre compilation, indique un nouveau dossier avec `--out`. L’option `--test` lance les tests de l’interface. Depuis l’archive complète des sources, `--sources sources` réutilise les arbres déjà préparés. Cargo peut encore consulter son index en ligne.

Le paquet de référence a été compilé depuis Windows pour Linux avec Rust et Zig. Une compilation native peut produire une empreinte différente. Cette édition européenne désactive le fournisseur Pretendo, la réparation automatique des comptes, la caméra externe, le catalogue de succès et sa passerelle. La préparation des sources retire les identifiants réseau partagés du moteur d’origine. Les réglages de compilation figurent ci-dessus. Ne publie jamais de dossier de jeu, de clé, de sauvegarde, de module de jeu généré ni de rapport brut. Garde les notices et les sources correspondantes avec le binaire.

## Validation

```sh
python3 -I -B package/test_pack.py
python3 -B -m unittest discover -s tools -p 'test_*.py'
```

The installer passed 21 simulated checks. The report reader passed four. In an isolated Linux VM with Zig already available, a normal user ran the release installer from a fresh profile with a privately supplied European base game. The installer compiled all 239 translation units, launched the game for 300 frames, then backed up a synthetic Steam shortcuts file and verified its new entry. The test simulated the confirmation dialogs. It did not run the Steam client or exercise a compiler download, real controls or a physical screen.

L’installateur a passé 21 tests simulés et l’outil de synthèse en a passé quatre. Dans une machine virtuelle Linux avec Zig déjà disponible, l’installateur a recompilé les 239 fichiers depuis une copie européenne privée, lancé 300 images puis sauvegardé et mis à jour un fichier de raccourcis Steam de test. Les confirmations étaient simulées. Ce test ne couvre ni le téléchargement du compilateur, ni le client Steam, ni les commandes et l’écran physiques.

The clean Linux build passed 96 frontend tests, 15 targeted graphics tests and a 300-frame headless Vulkan launch on llvmpipe. These tests run without a physical display. The complete GPU suite had 214 passes, three ignored cases and three failures also seen on the unmodified baseline under the same software renderer.

La version Linux reconstruite a réussi 96 tests de l’application, 15 tests graphiques ciblés et un démarrage de 300 images avec Vulkan logiciel. La suite graphique complète compte 214 réussites, 3 tests ignorés et les 3 échecs déjà observés sur le moteur d’origine dans la même machine virtuelle.

- `raster::tests::programs_that_never_end_draw_like_the_interpreter`
- `raster::tests::the_gpu_blends_and_masks_like_the_cpu`
- `raster::tests::the_gpu_decodes_vertex_arrays_like_the_cpu`

For the physical Deck measurements see [performance.md](performance.md). Those runs used the private test installer. The public package keeps the same V4 renderer and frame pacing, uses a separate profile and disables the Pretendo provider. Only local solo play is supported. Optional features such as the mod browser and room connections can still use the network. The public package still needs an installation test on a physical Steam Deck.
