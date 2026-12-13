# MK7 Deck V4

**Steam Deck OLED · Linux x86-64 · Cartouche européenne · Jeu solo local · Préversion 1**

[English](README.md) · [Installation](package/README.md#français) · [Mesures](docs/performance.md#français) · [Compilation](docs/build.md) · [Notes de version](RELEASE.md)

Cette adaptation de [Mario Kart 7 Recompiled 1.2.3](https://github.com/nvd123-YT/MK7Recomp/releases/tag/v1.2.3) vise les saccades de l’Autodrome Luigi. Le jeu tourne en local sur le Deck, sous Linux avec Vulkan. Le PC peut rester éteint.

**Projet d’origine** · [nvd123-YT](https://github.com/nvd123-YT) et les [contributeurs de MK7Recomp](https://github.com/nvd123-YT/MK7Recomp/graphs/contributors) ont développé Mario Kart 7 Recompiled. [fearkov](https://github.com/fearkov) a créé [Zakuro](https://github.com/fearkov/zakuro) et [3dsrecomp](https://github.com/fearkov/3dsrecomp). Ce correctif adapte [son travail sur les copies de textures avec Vulkan](https://github.com/fearkov/zakuro/commit/fb8388f0dec7fd03d8e6a8a694ecaba252f60850).

Ce projet indépendant, développé avec l’aide de l’IA, adapte la gestion des copies et la cadence des images sur Deck. Il ajoute des outils de mesure et un installateur. Signale les problèmes propres à cette version dans ce dépôt.

[**Télécharger la RC1 pour SteamOS**](https://github.com/LeVibeCodeur/mk7-deck-v4/releases/tag/v4.0.0-rc.1) · Ta propre copie européenne déchiffrée est nécessaire. Le jeu reste à ta charge.

## Résultats sur Steam Deck OLED

| Après chargement du circuit | V3 | V4 |
|---|---:|---:|
| Images sautées | 53 | **0** |
| Images envoyées par seconde en moyenne | 59,45 | **59,83** |
| Intervalles d’au moins 25,071 ms | 60 | **4** |

Une course par version, sur la même console avec les versions de test. La préversion publique conserve les optimisations de rendu et de cadence, désactive le fournisseur Pretendo et utilise un profil séparé. La V4 a envoyé les 8 773 images calculées pendant la période étudiée. Le rapport suit les envois au système d’affichage. Il ne garantit ni chaque rafraîchissement de la dalle ni les mêmes performances sur les autres circuits. [Méthode et limites](docs/performance.md#français).

Sur un autre essai couvrant la [coupe Carapace complète](docs/shell-cup.md), la moyenne atteint 59,84 envois/s après les quatre reprises. En incluant la première mesure de chaque reprise, 3 images sur 34 778 ont été sautées.

## Jouer

1. Télécharge **MK7-Deck-v4.0.0-rc.1-linux-x86_64.zip** dans la publication. Extrais tout le dossier sur le Deck en mode Bureau. Les archives « Source code » de GitHub sont destinées aux développeurs.
2. Prépare ta propre copie européenne déchiffrée, obtenue légalement, de référence CTR-P-AMKP. Pour une première installation, ouvre le terminal dans le dossier extrait et adapte le chemin dans la commande ci-dessous. Si tu as déjà une installation compatible, [vérifie les deux fichiers attendus](package/README.md) et passe directement à l’étape 3.

```sh
python3 -I -B installer.pyz --lang fr --prepare-game "/chemin/vers/ton/MK7.cci"
```

3. Quitte Steam. Ouvre **Installer MK7 Deck V4** et confirme le test et l’ajout du raccourci. La préversion publique utilise ses propres sauvegardes.
4. Retourne en mode Jeu. Lance **Mario Kart 7 - Deck V4** dans les jeux hors Steam. Laisse Proton désactivé.

Seul le jeu solo en local est pris en charge. Des fonctions facultatives comme le catalogue de mods peuvent encore accéder au réseau. Le premier démarrage peut nécessiter le téléchargement d’un compilateur. Aucun jeu, aucune clé et aucun module de jeu compilé ne sont fournis. Garde ta copie, le code produit et ta progression en local. Pour cette préversion, utilise le jeu européen de base sans mise à jour. [Installation et restauration](package/README.md#français).

## Tester un autre circuit

Garde le mode **A** pendant la course. F10 change l’écran affiché. L3 ou F4 bascule entre les deux modes. Le mode B reprend les copies et la cadence d’origine. Il ne reproduit pas la V3.

Quitte le jeu et lance **Exporter le rapport MK7** avant de rejouer. Le fichier reste sur ta console. Avec [l’outil hors ligne](docs/performance.md#cli), partage uniquement les chiffres de synthèse en précisant le circuit et tes réglages.

## Développement

Le dépôt contient le [correctif V4](patches/deck-v4.patch), le lanceur natif et le code de l’installateur. [Compiler le paquet](docs/build.md) à partir des sources vérifiées ou de l’archive complète. Le binaire est fourni sans signature, avec ses sources et des empreintes SHA-256.

[GPL-3.0-or-later](LICENSE) · [Crédits et modifications](NOTICE.md) · [Composants tiers](THIRD_PARTY_NOTICES.md). Projet communautaire indépendant de Nintendo, de Valve et de l’équipe d’origine.
