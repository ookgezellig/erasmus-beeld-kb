# Scripts

De code die tijdens het maken is geschreven, ter inzage. Het zijn werkscripts en geen kant-en-klaar programma: bestandspaden zijn die van de werkomgeving, en tussenbestanden zitten niet in deze repo.

| Map | Wat het doet |
|---|---|
| `1-scan` | Beelden aan elkaar koppelen, camerastandpunten bepalen (met [COLMAP](https://colmap.github.io/) via pycolmap), diepte per beeld berekenen, samenvoegen tot een oppervlak |
| `2-relief-en-gezicht` | Fijn reliëf uit licht en schaduw, en het vormen van ogen, mond en baret |
| `3-verfijning` | Mantel en rug ontdoen van vlekken, en bont, boek, zuil, baret en haar uitwerken |
| `4-printbestanden` | De drie STL-bestanden met tekst en logo, en het slicerprofiel |
| `5-renders` | De afbeeldingen, GIF's en video's, en de maattekeningen (`tekening.py`). Het vierluik op de website komt uit `pose.py` en `pose_print.py` (waar stonden de fotografen) en `vierluik.py` |

## Tekst of datum op de print wijzigen

Bovenin `4-printbestanden/print.py` staan de tekst, de datum, de hoogte en de schaal. Het beeld zelf blijft daarbij gelijk. Het bestand `prd.npz` dat het script nodig heeft (het beeld met verdiept reliëf) is te groot voor deze repo.
