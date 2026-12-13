# MK7 Deck V4 · Shell Cup / Coupe Carapace

**Steam Deck OLED · MK7Recomp 1.2.3 · Mode A · 13 December 2026**

## Français

Sur un Grand Prix complet de la coupe Carapace avec la V4 de test, le moteur a envoyé **34 660 images sur 34 660** après la reprise du rendu de chaque circuit, soit **59,84 images/s** sur 9 min 39 s. Les 14 intervalles d’au moins 25,071 ms ont culminé à 48,10 ms. Aucun ralentissement prolongé n’apparaît sur cet essai.

| Circuit dans l’ordre du Grand Prix | Images envoyées | FPS moyens | FPS minimum sur ~0,5 s | Plus long intervalle |
|---|---:|---:|---:|---:|
| N64 · Autodrome Luigi | 8 509 | 59,83 | 58,49 | 48,10 ms |
| GBA · Château de Bowser 1 | 6 907 | 59,85 | 59,49 | 47,80 ms |
| Wii · Gorge Champignon | 8 977 | 59,84 | 59,57 | 40,04 ms |
| DS · Manoir de Luigi | 10 267 | 59,83 | 59,55 | 38,63 ms |

En incluant la première demi-seconde de reprise de chaque circuit, 3 images ont été sautées sur 34 778, dont deux au début de la première course et une au début de la quatrième. La session intégrale de 11 min 09 s compte 55 images sautées, dont 21 après le dernier circuit, et un envoi échoué au démarrage.

Le joueur a confirmé la coupe. Le rapport ne nomme pas les circuits. L’attribution suit [l’ordre du Grand Prix](https://fr.wikipedia.org/wiki/Mario_Kart_7) et les limites sont estimées à partir de l’activité de rendu. Le compteur mesure les envois au système d’affichage. Il ne garantit pas la cadence réelle de l’écran. Ce relevé porte sur la version de test déjà installée sur le Deck. L’installateur public reste à tester sur la console.

## English

One full Shell Cup Grand Prix on the V4 test build averaged **59.84 successful frame submissions per second** across 9 min 39 s of estimated race time after rendering resumed. All 34,660 frames were submitted. Fourteen intervals reached at least 25.071 ms, with a maximum of 48.10 ms. Including the first half-second of each restart, 3 of 34,778 frames were skipped. The full 11 min 09 s recording had 55 skipped frames, including 21 after the last course, and one failed submission at startup.

The player confirmed the cup. Course names follow the [standard Grand Prix order](https://www.mariowiki.com/Shell_Cup). The log tracks frame submissions. It cannot confirm every screen refresh. The new public installer still needs an on-device test.

## Measurement windows / Fenêtres de mesure

The four continuous runs of more than 100 consecutive samples with `draws > 0` identify the estimated course blocks. Exclude only the first sample in each block for the table. Use the sample end times below with the offline report reader.

Les quatre séquences de plus de 100 échantillons consécutifs avec `draws > 0` délimitent les courses estimées. Seul le premier échantillon de chaque séquence est écarté du tableau. Les bornes ci-dessous correspondent aux fins de fenêtre du rapport.

| Course | `--after` (s) | `--until` (s) |
|---|---:|---:|
| N64 Luigi Raceway | 50.07 | 192.28 |
| GBA Bowser Castle 1 | 201.94 | 317.33 |
| Wii Mushroom Gorge | 326.92 | 476.95 |
| DS Luigi’s Mansion | 486.72 | 658.31 |
