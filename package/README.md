# MK7 Deck V4 • Linux x86-64 preview / préversion

## English

**Original project** · [nvd123-YT](https://github.com/nvd123-YT) and the [MK7Recomp contributors](https://github.com/nvd123-YT/MK7Recomp/graphs/contributors) created Mario Kart 7 Recompiled. [fearkov](https://github.com/fearkov) created [Zakuro](https://github.com/fearkov/zakuro) and [3dsrecomp](https://github.com/fearkov/3dsrecomp). This patch adapts [fearkov’s Vulkan texture-copy work](https://github.com/fearkov/zakuro/commit/fb8388f0dec7fd03d8e6a8a694ecaba252f60850).

This preview supports local solo play. Pretendo is disabled. Optional features such as the mod browser and multiplayer rooms can still use the network.
Use SteamOS Desktop Mode with Python 3.10+ and a local Linux filesystem.
Extract the **whole folder** and open a terminal there. No administrator access is required.

**First use with your own dump** — If `~/Games/MK7-Deck` does not exist,
run the following command and replace the quoted path. It reads a decrypted
EU cartridge image, copies it, then recompiles the game locally. Keep the
terminal open until it finishes. Allow 6 GiB free plus the size of the game image. Plug in the Deck.
The runtime may download Zig on first use when no C compiler is available.
Use a trusted compiler. The game itself is never downloaded.

```sh
python3 -I -B installer.pyz --prepare-game "/path/to/your/MK7.cci"
```

**Already prepared** — Skip that step if both files below exist. The preparer
refuses to overwrite any existing base directory, even an incomplete one.
Use an unmodified base game without updates for this preview.

| Path | Required file |
| --- | --- |
| `~/Games/MK7-Deck/games/MK7.cci` | Your own compatible, decrypted European cartridge dump, CTR-P-AMKP |
| `~/Games/MK7-Deck/lib/0004000000030700.so` | The matching Linux x86-64 module you built locally for MK7Recomp 1.2.3 |

**Only use a module you compiled yourself.** It runs native code during
installation and play. Region and ELF checks cannot establish trust. The two
files are not included. Leave them at these paths after installation.

1. Copy the complete generated release folder to a local directory. Close the
   game, then quit Steam from its menu.
2. Open **Install MK7 Deck V4** in Dolphin and confirm. If needed, allow
   execution or use the terminal command below. A headless 300-frame check
   uses a temporary profile. It does not test controller mapping or frame rate.
3. Return to Gaming Mode. Open **Library → Non-Steam → Mario Kart 7 - Deck V4**.
   Leave compatibility tools off. No Proton is needed.
4. Mode A is the default. Run a full race without touching L3 or F4.
   Quit normally. Before playing again, use **Export MK7 report** in Desktop
   Mode. The installer copies the latest text report into your home directory.
   Review the file before sharing it.

The installer adds one shortcut for the most recent native Steam account.
It backs up an existing `shortcuts.vdf` alongside it before changing it.
If you prefer manual setup or Steam cannot be identified, use `--no-steam`
and add `~/Games/MK7-Deck-V4/Jouer` as a non-Steam game.

**Saves and recovery.** Back up important saves. The first install copies
`data/settings.toml` and `data/user/` from `~/Games/MK7-Deck` if present.
Otherwise it uses a fresh profile with Vulkan, 3× resolution, top screen
and VSync. Future saves live separately in `~/Games/MK7-Deck-V4/data`.
Reinstalling the same build checks it without resetting progress. A different
public V4 build keeps a backup under `~/Games/MK7-Deck-V4-backup-…`.
Use `--restore` to return to the previous public V4 build and its saves.
This archives the newer profile. To stop using a first install, remove its
shortcut from Steam and archive its directory. Earlier private test profiles
are never imported or replaced. Recording tools such as FFmpeg are not
included. Symbolic links in the game and profile directories are unsupported.

## Français

**Projet d’origine** · [nvd123-YT](https://github.com/nvd123-YT) et les [contributeurs de MK7Recomp](https://github.com/nvd123-YT/MK7Recomp/graphs/contributors) ont développé Mario Kart 7 Recompiled. [fearkov](https://github.com/fearkov) a créé [Zakuro](https://github.com/fearkov/zakuro) et [3dsrecomp](https://github.com/fearkov/3dsrecomp). Ce correctif adapte [son travail sur les copies de textures avec Vulkan](https://github.com/fearkov/zakuro/commit/fb8388f0dec7fd03d8e6a8a694ecaba252f60850).

Cette préversion prend en charge le jeu solo en local. Pretendo est désactivé. Les fonctions facultatives comme le catalogue de mods et les salons multijoueurs peuvent encore accéder au réseau.
Passe en mode Bureau sous SteamOS avec Python 3.10 ou plus récent.
Extrais **tout le dossier** sur un disque local et ouvre un terminal dans ce dossier.

**Première utilisation** — Si `~/Games/MK7-Deck` n’existe pas, adapte le chemin
entre guillemets ci-dessous. La commande copie ta propre image européenne
déchiffrée, puis recompile le jeu sur ta machine. Utilise le jeu de base sans mise
à jour. Prévois 6 Gio libres en plus du poids du jeu et branche le Deck. Laisse le terminal ouvert
jusqu’au message de fin. Si aucun compilateur C n’est disponible, le moteur
peut télécharger Zig au premier lancement. Le jeu reste à ta charge.

```sh
python3 -I -B installer.pyz --lang fr --prepare-game "/chemin/vers/ton/MK7.cci"
```

**Installation existante** — Si les deux fichiers du tableau anglais sont déjà
en place, passe cette étape. La commande refuse de remplacer un dossier de base
existant, même incomplet. Elle ne modifie aucun raccourci Steam.

**Utilise uniquement un module que tu as compilé toi-même.** Il exécute du
code natif dès le test d’installation. Les contrôles de région et de format
ne garantissent pas son origine. Garde les deux fichiers à leur emplacement.

1. En mode Bureau sur SteamOS avec Python 3.10 ou plus récent, copie le
   dossier de sortie entier sur le Deck. Ferme le jeu puis quitte Steam via
   son menu.
2. Depuis Dolphin, ouvre **Installer MK7 Deck V4** et confirme. Autorise son
   exécution si nécessaire ou utilise la commande ci-dessous. Le test de
   démarrage de 300 images utilise un profil temporaire sans fenêtre. Il ne
   vérifie ni la manette ni les performances en course.
3. En mode Jeu, ouvre **Bibliothèque → Hors Steam → Mario Kart 7 - Deck V4**.
   Laisse les outils de compatibilité désactivés.
4. Le mode A est actif au lancement. Termine une course sans toucher à L3
   ou F4. Quitte normalement. Avant de relancer le jeu, ouvre **Exporter le
   rapport MK7** en mode Bureau. Relis le fichier texte copié dans ton
   dossier personnel avant de le partager. Aucun envoi automatique.

L’installateur ajoute un raccourci au compte Steam natif le plus récent.
Il sauvegarde le fichier `shortcuts.vdf` existant à côté de l’original avant
tout changement. Pour éviter la modification de Steam ou si le profil est
ambigu, utilise `--no-steam` puis ajoute `~/Games/MK7-Deck-V4/Jouer` comme
jeu hors Steam.

**Progression et restauration.** Sauvegarde tes parties importantes.
À la première installation, les réglages `data/settings.toml` et les données
`data/user/` de `~/Games/MK7-Deck` sont copiés s’ils existent. Le profil
par défaut utilise Vulkan, le rendu 3×, l’écran supérieur et la VSync.
La suite de la progression reste séparée dans `~/Games/MK7-Deck-V4/data`.
Relancer le même installateur vérifie le jeu et conserve la progression.
Une autre compilation publique V4 archive la précédente dans
`~/Games/MK7-Deck-V4-backup-…`. L’option `--restore` rétablit cette version
et sa progression, et archive la plus récente. Pour retirer une première
installation, supprime le raccourci dans Steam puis archive son dossier.
Les profils de test privés restent indépendants. FFmpeg ne fait pas partie
du paquet. Les liens symboliques dans le jeu et le profil ne sont pas pris
en charge.

## Terminal

Choose one command in the generated folder. Add `--lang en` or `--lang fr`
to select a language. / Dans le dossier généré, choisis une seule commande.
Ajoute `--lang fr` ou `--lang en` pour changer la langue.

```sh
python3 -I -B installer.pyz
python3 -I -B installer.pyz --no-steam
python3 -I -B installer.pyz --export
python3 -I -B installer.pyz --restore
```

The installer does not require administrator privileges. / Aucun droit
administrateur n’est requis.
