# MK7 Deck V4 · v4.0.0-rc.1

**Preview for Steam Deck OLED · Préversion pour Steam Deck OLED**

### English

**Original project** · [nvd123-YT](https://github.com/nvd123-YT) and the [MK7Recomp contributors](https://github.com/nvd123-YT/MK7Recomp/graphs/contributors) created Mario Kart 7 Recompiled. [fearkov](https://github.com/fearkov) created [Zakuro](https://github.com/fearkov/zakuro) and [3dsrecomp](https://github.com/fearkov/3dsrecomp). This patch adapts [fearkov’s Vulkan texture-copy work](https://github.com/fearkov/zakuro/commit/fb8388f0dec7fd03d8e6a8a694ecaba252f60850).

This independent, AI-assisted Steam Deck patch adds copy scheduling, frame pacing, diagnostics and an installer. Please send Deck-specific reports to this project.

Use **MK7-Deck-v4.0.0-rc.1-linux-x86_64.zip** on SteamOS. Extract the entire folder and follow its README. You need your own decrypted European base game (CTR-P-AMKP). First-time setup can build the matching module locally. No game data is provided.

V4 schedules some GPU work earlier, reduces redundant texture checks and waits for two frames of lateness before permitting a catch-up skip in normal mode A. It keeps both depth reads. The test profile defaults to 3× Vulkan with the top screen and VSync when no settings are imported.

In a test build on one post-load Luigi Raceway run, V4 skipped 0 of 8,773 frames. V3 skipped 53 of 8,499. Four long intervals remained. A separate full Shell Cup test recorded 34,660 out of 34,660 frames submitted after restarts, with 14 intervals of at least 25.071 ms. Including restarts, 3 of 34,778 frames were skipped. Other cups and the public installer on a physical Deck need further testing. Only local solo play is supported. Pretendo, the original achievement bridge and the external camera are disabled. The public build omits shared online credentials. Optional features can still use the network. FFmpeg is omitted. Three existing software Vulkan test failures are documented in the build notes.

### Français

**Projet d’origine** · [nvd123-YT](https://github.com/nvd123-YT) et les [contributeurs de MK7Recomp](https://github.com/nvd123-YT/MK7Recomp/graphs/contributors) ont développé Mario Kart 7 Recompiled. [fearkov](https://github.com/fearkov) a créé [Zakuro](https://github.com/fearkov/zakuro) et [3dsrecomp](https://github.com/fearkov/3dsrecomp). Ce correctif adapte [son travail sur les copies de textures avec Vulkan](https://github.com/fearkov/zakuro/commit/fb8388f0dec7fd03d8e6a8a694ecaba252f60850).

Ce projet indépendant, développé avec l’aide de l’IA, adapte la gestion des copies et la cadence des images sur Deck. Il ajoute des outils de mesure et un installateur. Signale les problèmes propres à cette version dans ce dépôt.

Sur SteamOS, choisis **MK7-Deck-v4.0.0-rc.1-linux-x86_64.zip**. Extrais tout le dossier et suis le guide inclus. Il faut ta propre copie européenne déchiffrée du jeu de base (CTR-P-AMKP). La première installation peut compiler le module localement. Aucune donnée du jeu n’est fournie.

La V4 anticipe une partie du rendu GPU et réduit les vérifications de textures. En mode A normal, elle tolère deux images de retard avant d’autoriser un saut de rattrapage. Elle conserve les deux lectures de profondeur. Sans réglages importés, le profil utilise Vulkan à 3×, l’écran supérieur et la synchronisation verticale.

Sur un essai de l’Autodrome Luigi avec la version de test après chargement, la V4 a sauté 0 image sur 8 773. La V3 en avait sauté 53 sur 8 499. Quatre intervalles longs subsistent. Un autre essai sur la coupe Carapace complète compte 34 660 envois sur 34 660 après reprise, avec 14 intervalles d’au moins 25,071 ms. En incluant les reprises, 3 images sur 34 778 ont été sautées. Les autres coupes et l’installation publique sur une vraie console restent à tester. Seul le jeu solo local est pris en charge. Pretendo, le module de succès et la caméra externe sont désactivés. Les identifiants réseau partagés ont été retirés. Certaines options peuvent encore accéder au réseau. FFmpeg est absent. La documentation technique détaille trois échecs déjà présents dans les tests Vulkan logiciels.

### Files / Fichiers

- **MK7-Deck-v4.0.0-rc.1-linux-x86_64.zip** — SteamOS installer / installateur SteamOS
- **MK7-Deck-v4.0.0-rc.1-source.zip** — matching source, dependency archives, scripts and licenses / sources correspondantes, dépendances, scripts et licences
- **SHA256SUMS** — download checksums / empreintes à vérifier

```sh
sha256sum -c SHA256SUMS
```

Run in the folder containing both ZIPs and SHA256SUMS. / Exécuter dans le dossier contenant les deux ZIP et SHA256SUMS.
