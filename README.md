# MK7 Deck V4

**Steam Deck OLED · Linux x86-64 · European cartridge · Solo preview · Release candidate 1**

[Français](README.fr.md) · [Install](package/README.md) · [Results](docs/performance.md) · [Build](docs/build.md) · [Release notes](RELEASE.md)

MK7 Deck V4 is a community performance patch for [Mario Kart 7 Recompiled 1.2.3](https://github.com/nvd123-YT/MK7Recomp/releases/tag/v1.2.3). It targets short stalls on Luigi Raceway. The native Linux build uses Vulkan, runs locally and can launch in Steam Gaming Mode with the PC switched off.

**Original project** · [nvd123-YT](https://github.com/nvd123-YT) and the [MK7Recomp contributors](https://github.com/nvd123-YT/MK7Recomp/graphs/contributors) created Mario Kart 7 Recompiled. [fearkov](https://github.com/fearkov) created [Zakuro](https://github.com/fearkov/zakuro) and [3dsrecomp](https://github.com/fearkov/3dsrecomp). This patch adapts [fearkov’s Vulkan texture-copy work](https://github.com/fearkov/zakuro/commit/fb8388f0dec7fd03d8e6a8a694ecaba252f60850).

This independent, AI-assisted Steam Deck patch adds copy scheduling, frame pacing, diagnostics and an installer. Please send Deck-specific reports to this project.

[**Download RC1 for SteamOS**](https://github.com/LeVibeCodeur/mk7-deck-v4/releases/tag/v4.0.0-rc.1) · Bring your own decrypted European base game. No game data is included.

## What changed on the Deck?

| After the track loaded | V3 | V4 |
|---|---:|---:|
| Frames skipped | 53 | **0** |
| Average submissions per second | 59.45 | **59.83** |
| Intervals of at least 25.071 ms | 60 | **4** |

One manual run per version on the same Deck using the test builds. This public package keeps the same graphics and pacing changes, disables the Pretendo provider and uses a separate profile. V4 submitted all 8,773 frames in the measured interval. The test recorded submissions to the display system. It cannot certify every screen refresh or guarantee the same result on other tracks. [See how the runs were compared](docs/performance.md).

A separate [full Shell Cup test](docs/shell-cup.md) averaged 59.84 submissions/s after the four restarts. Including the first sample of each restart, 3 of 34,778 frames were skipped.

## Play

1. Download **MK7-Deck-v4.0.0-rc.1-linux-x86_64.zip** from the release. Extract the complete folder on the Deck in Desktop Mode. The automatic GitHub source downloads are for developers.
2. Prepare your own legally obtained, decrypted European cartridge image (CTR-P-AMKP). For a new setup, open a terminal in the extracted folder and run the command below with your own path. If your compatible local base is already installed, [check the two required files](package/README.md) and skip this command.

```sh
python3 -I -B installer.pyz --prepare-game "/path/to/your/MK7.cci"
```

3. Quit Steam. Open **Install MK7 Deck V4** and confirm the local test and shortcut. The public build has its own save directory.
4. Return to Gaming Mode and open **Mario Kart 7 - Deck V4** under Non-Steam. Leave Proton disabled.

Only local solo play is supported. Optional features such as mod browsing can still use the network. The first setup may fetch a compiler. No game, keys or compiled game module are included. Keep your dump, generated code and saves private. This preview targets the unmodified EU base game. [Installation, backup and recovery](package/README.md).

## Test another track

Leave mode **A** active for the whole race. F10 switches the screen layout. Pressing L3 or F4 changes the test mode. Mode B restores the original copy and presentation policies. It does not reproduce V3.

After quitting, select **Export MK7 report** before reopening the game. The report stays local. Use the [offline summarizer](docs/performance.md#cli) and share only aggregate numbers with the track name and your settings.

## For developers

The repository contains the [V4 patch](patches/deck-v4.patch), a native launcher and the installer source. [Rebuild the package](docs/build.md) from verified upstream inputs or the prepared source archive. The release includes the matching source archive and SHA-256 checksums. The binary is unsigned.

[GPL-3.0-or-later](LICENSE) · [Attribution and changes](NOTICE.md) · [Third-party notices](THIRD_PARTY_NOTICES.md). Unofficial and independent of Nintendo, Valve and the upstream maintainers.
