# swan_lake_analysis (score-sync analysis sub-project)

Created on 2026-12-10 by copying and merging two folders from the Claude project files. The originals are unchanged.
- music-score-sync/ : score–video sync analysis of solo1 (Bourmeister) and Windsor solo2 (Matthew Bourne)
- solo2-fancam-reanalysis/ : re-analysis of the fancam solo2 (2019 audience fancam) using the same method

## Video previews
Short looping previews (6 s, from 0:40) of the score-sync videos with landmarks and movement candidates. The full result videos are not included in this repository (see Source recordings).

| solo1 (Bourmeister) | Fancam solo2 (Matthew Bourne) |
|---|---|
| ![solo1](previews/solo1.gif) | ![fancam_solo2](previews/fancam_solo2.gif) |

## Source recordings
Video files (source recordings and the score-sync result videos) are **not redistributed** here for copyright reasons. The analysis used these recordings:

| ID | Performance | Source | Passage |
|---|---|---|---|
| P1 (solo1) | Bourmeister production (1953; Act II after Ivanov), Svetlana Zakharova, Ballet of the Teatro alla Scala, 2004 | TDK video release DVWW-BLSL; analysed copy: https://www.youtube.com/watch?v=6LKyWPmtX7Y&t=3960s | Act II No. 13-II, Moderato assai (50 measures); clip 1:06:00–1:08:28 (music 12.23–144.30 s into the clip) |
| P2 (windsor_solo2) | Matthew Bourne's *Swan Lake*, Richard Winsor, Sadler's Wells, 2011 | Official film (dir. Ross MacGibbon, 2012) (TO COMPLETE: YouTube URL if that copy was used) | Same passage; clip starts in measure 2 |
| P3 (fancam_solo2) | Same Bourne production, Max Westwell, New Wimbledon Theatre, 20 April 2019 | Audience recording, https://www.youtube.com/watch?v=J10I_w7u01I&t=1204s | From 20:04 |
| Score reference | London Symphony Orchestra with scrolling full score | https://www.youtube.com/watch?v=Qlz8GXj6sn4 | No. 13-II at 1:03:27–1:05:06 |

## Reproducing the results
- All statistics in the revised manuscript can be reproduced without any video: `python analysis_revision/reanalysis.py` and `python analysis_revision/figures.py` read only the bar maps, per-measure tables, landmark JSON and segment CSVs in this repository.
- To regenerate landmarks or result videos, obtain the recordings from the sources above, cut the passage at the listed start times, and run the scripts in `scripts/` (input paths must be adjusted, see Notes).

## Folders
| Folder | Contents |
|---|---|
| score/ | Swan Lake Op.20a score, pages 283–287 (images) |
| solo1/ | Music–score bar mapping table, per-frame movement candidates, movement segments, bar table |
| windsor_solo2/ | Same layout as solo1 (original file names solo2_* prefixed with windsor_) |
| fancam_solo2/ | Landmark coordinates JSON (swan section), bar mapping table, movement segments, per-frame movement candidates, bar table |
| comparison/ | Per-bar metrics and movement candidates (xlsx), bar comparison from direct video–audio alignment (xlsx), fancam re-analysis comparison (xlsx), comparison figures |
| scripts/score_sync_solo1_windsor_solo2/ | Original scripts from music-score-sync, unchanged |
| scripts/fancam_solo2_reanalysis/ | Original scripts from solo2-fancam-reanalysis, unchanged |
| frontend/ | AnnChor English analysis UI (copy of dana_new\annchor_studio_en). Run with start.cmd; uses dana_new\venv and dana_new\models |
| paper/ | Paper PDF (Odette_Solo_English.pdf = revised methods-paper manuscript, 2026-12-10; the original version is in git history). Editable source in paper/revision/ (docx, md) with the Korean change summary CHANGES_ko.md |
| analysis_revision/ | Measure-level reanalysis script, figures and results used in the revised manuscript |
| previews/ | Looping GIF previews of the score-sync videos, used in this README |

## Notes
- File names were translated to English on 2026-12-10 (score_sync, landmarks, movement_candidates, bar_table, bar_map, fancam, windsor). Code comments, chart labels, and xlsx/csv sheet names and column headers are still in Korean.
- The scripts may still use cloud workspace paths (/mnt/project-files/...) or original file names. Output file names in the scripts were updated to the new English names. To re-run them here, change the input paths to point at this folder.
- The source videos (solo1_1080.mp4, solo2.mp4, fancam video) and the score-sync result videos are kept locally (dana_new\data and the local copy of this folder) and are excluded by .gitignore.
- The fancam figures used in the paper are based on the recomputed values in project-files/method-verification/ (31.09 / 25.59).
