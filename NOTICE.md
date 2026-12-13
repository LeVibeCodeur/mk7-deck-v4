# MK7 Deck V4 · community preview

**Original project** · [nvd123-YT](https://github.com/nvd123-YT) and the [MK7Recomp contributors](https://github.com/nvd123-YT/MK7Recomp/graphs/contributors) created Mario Kart 7 Recompiled. [fearkov](https://github.com/fearkov) created [Zakuro](https://github.com/fearkov/zakuro) and [3dsrecomp](https://github.com/fearkov/3dsrecomp). This patch adapts [fearkov’s Vulkan texture-copy work](https://github.com/fearkov/zakuro/commit/fb8388f0dec7fd03d8e6a8a694ecaba252f60850).

This independent, AI-assisted Steam Deck patch adds copy scheduling, frame pacing, diagnostics and an installer. Please send Deck-specific reports to this project.

Modified 13 December 2026. Unofficial project for Linux x86-64, based on [Mario Kart 7 Recompiled v1.2.3](https://github.com/nvd123-YT/MK7Recomp/tree/b4a17f0189a8217e0a5482149ff7d3e0fd8cadd1). The changes and accompanying tools are offered under [GPL-3.0-or-later](LICENSE), without warranty. Existing copyrights, attributions and terms remain applicable. See [LICENSE-MIT](LICENSE-MIT) and [upstream third-party notices](THIRD_PARTY_NOTICES.md).

The patch adapts Vulkan work by [fearkov](https://github.com/fearkov/zakuro/commit/fb8388f0dec7fd03d8e6a8a694ecaba252f60850) and adds copy budgeting, depth scheduling, surface lookups, pacing and local telemetry. The launcher, packaging and test utilities are community additions. The build uses [3dsrecomp](https://github.com/fearkov/3dsrecomp/tree/730fbac3b104a904d1a3d2faab8b3c903fad7a09) and its ABI under MIT. This local-play edition disables the Pretendo provider and automatic account repair and removes shared online credentials and their test fixtures in the source preparation step. This edition omits the third-party achievement SDK and catalogue, FFmpeg and Linux camera capture. References to other packages in the upstream notices describe their own releases.

The build uses upstream’s open-source Mii fallback, GPL-2.0-or-later. See [provenance](licenses/mii/README.md) and [terms](licenses/mii/COPYING). Other dependencies retain their respective licenses.

No affiliation with Nintendo, Valve or the upstream authors. Mario Kart 7, Steam and Steam Deck are trademarks of their respective owners. There is no game, decryption key, generated game code, compiled game library or user profile in this project. Supply your own lawfully obtained, compatible dump. Keep the game and its native module on your own devices.
