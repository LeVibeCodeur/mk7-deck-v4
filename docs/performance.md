# Steam Deck OLED · Luigi Raceway / Autodrome Luigi

[English](#english) · [Français](#français) · [CLI](#cli)

| Metric / Mesure | V3 | V4 |
|---|---:|---:|
| Analyzed time / Durée analysée (s) | 142.08 | 146.62 |
| Successful submissions / Images envoyées | 8 446 / 8 499 | 8 773 / 8 773 |
| Frames skipped / Images sautées | 53 | **0** |
| Failed submissions / Envois échoués | 0 | 0 |
| Mean simulation rate / Simulation moyenne (FPS) | 59.82 | 59.83 |
| Mean submission rate / Envois moyens par seconde | 59.45 | **59.83** |
| Lowest window rate / Envois par seconde, pire fenêtre (~0.5 s) | 29.05 | 58.62 |
| Intervals ≥ 25.071 ms / Intervalles ≥ 25,071 ms | 60 | 4 |
| Longest interval / Plus grand intervalle (ms) | 57.215 | 34.612 |
| Peak lateness / Retard maximal (ms) | 51.779 | 5.434 |
| Depth tiles read / Tuiles de profondeur lues | 886 | 668 |
| Mean time per tile / Temps moyen par tuile (ms) | 2.537 | 1.587 |

## English

On one Steam Deck OLED, the V4 run submitted every simulated frame after loading. Four intervals still exceeded 1.5 game frames. The report measures successful submissions to the display system. It cannot confirm what the panel displayed on each refresh.

**Scope.** One manual Shell Cup run per version in mode A at normal speed. We excluded startup and the grid transition, then kept every remaining sample, including the final V4 window at 58.62 FPS. The excluded V4 transition included a 55.33 FPS window and one skipped frame. The report has no lap markers. Driving lines, durations and tile counts differed, so these results cannot isolate any one optimization or predict other courses.

**Next checks**

- [ ] Repeat Luigi Raceway with the same class, kart, graphics, refresh rate and power limits. Record cold and warm runs separately.
- [ ] Test all four Special Cup tracks. See the [separate Shell Cup run](shell-cup.md). Check both screens, audio and input response through the finish.
- [ ] Quit normally and export before relaunching. Share the build, course, settings, summary and any visible hitch with its approximate time. Keep personal files, game data and raw logs local.

## Français

Sur un Steam Deck OLED, la V4 a envoyé chaque image calculée après le chargement. Quatre intervalles ont tout de même dépassé une fois et demie la durée normale d’une image. Le rapport mesure les envois réussis au système d’affichage. Il ne permet pas de confirmer ce que la dalle a affiché à chaque rafraîchissement.

**Périmètre.** Une course manuelle par version en coupe Carapace, mode A, vitesse normale. Nous avons écarté le démarrage et la transition vers la grille, puis conservé tous les échantillons suivants, y compris le dernier à 58,62 FPS en V4. La transition exclue en V4 comprenait une fenêtre à 55,33 FPS et une image sautée. Le rapport ne marque pas les tours. Les trajectoires, durées et nombres de lectures diffèrent. On ne peut donc ni isoler l’effet d’une seule optimisation ni généraliser aux autres circuits.

**Prochains essais**

- [ ] Refaire l’Autodrome Luigi à cylindrée, kart, graphismes, fréquence d’écran et limites de puissance identiques. Distinguer le premier lancement des suivants.
- [ ] Tester les quatre circuits de la coupe Spéciale. Voir aussi le [relevé de la coupe Carapace](shell-cup.md). Vérifier les deux écrans, le son et les commandes jusqu’à l’arrivée.
- [ ] Quitter normalement et exporter avant de relancer. Indiquer la version, le circuit, les réglages, le résumé et le moment de toute saccade. Garder les fichiers personnels, données du jeu et journaux bruts en local.

## CLI

[Offline helper / Outil hors ligne](../tools/summarize.py) · Python 3.9+

Run from the repository root with your own file names. Omit the bounds for the whole report. The times below apply only to these two runs. Use your own sample end times.

Depuis la racine du dépôt, remplacer les noms de fichiers et les bornes par ceux de son essai. Omettre les bornes pour traiter tout le rapport. Les valeurs ci-dessous correspondent aux deux sessions testées.

```sh
python3 tools/summarize.py report.txt
python3 tools/summarize.py v3.txt --after 33.83 --until 175.91
python3 tools/summarize.py v4.txt --after 41.81 --until 188.44
```

The helper groups intervals by mode and speed. It estimates sample duration from the rounded simulation rate. The minimum uses the reported `present` rate per window. GPU wait and tile timings can overlap.

L’outil regroupe les intervalles par mode et vitesse. Il estime leur durée à partir de la fréquence de simulation arrondie. Le minimum utilise le champ `present` de chaque fenêtre. Les temps d’attente GPU et de lecture des tuiles peuvent se chevaucher.

```text
--after < t_s ≤ --until
seconds = Σ(frames / fps)
present_fps = Σ(shown) / seconds
ms_per_depth_tile = Σ(depth_tile_ms × frames) / Σ(depth_tiles)
```
