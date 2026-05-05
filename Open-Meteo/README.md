# Open-Meteo fetch skripty

Tento priecinok obsahuje 2 hlavne skripty:
- `fetch_prediction.py` - stiahne predikcne data (historical forecast API)
- `fetch_reality.py` - stiahne realne historicke data (archive API)

Zdielana logika (geocoding, cache, konverzia) je v `openmeteo_utils.py`.

## Instalacia

```powershell
cd C:\Users\adoli\Documents\bc_liba_final\Open-Meteo
python -m pip install -r .\requirements.txt
```

## 1) Predikcia - `fetch_prediction.py`

Pouziva **Historical Forecast API** - umoznuje stiahnut predikcne data aj pre minulost.

### Hourly priklad (teplota + oblacnost)

```powershell
python .\fetch_prediction.py --city Zilina --start-date 2026-03-01 --end-date 2026-03-02 --mode hourly --hourly temperature_2m,cloud_cover
```

### Daily priklad (osvit)

```powershell
python .\fetch_prediction.py --city Zilina --start-date 2026-03-01 --end-date 2026-03-07 --mode daily --daily sunshine_duration
```

## 2) Realita - `fetch_reality.py`

Pouziva **Archive API** - realne namerane historicke data.

### Hourly priklad (teplota + oblacnost + dazd + snezenie)

```powershell
python .\fetch_reality.py --city Zilina --start-date 2026-03-01 --end-date 2026-03-02 --mode hourly --hourly temperature_2m,cloud_cover,rain,snowfall
```

### Daily priklad (osvit + hodiny zrazok)

```powershell
python .\fetch_reality.py --city Zilina --start-date 2026-03-01 --end-date 2026-03-07 --mode daily --daily sunshine_duration,precipitation_hours
```

## Najdolezitejsie argumenty

| Argument | Popis | Priklad |
|---|---|---|
| `--city` | Nazov mesta | `Zilina` |
| `--start-date` | Datum od | `2026-03-01` |
| `--end-date` | Datum do | `2026-03-07` |
| `--mode` | `hourly` alebo `daily` | `--mode hourly` |
| `--hourly` | Zoznam hourly premennych (CSV) | `temperature_2m,cloud_cover` |
| `--daily` | Zoznam daily premennych (CSV) | `sunshine_duration` |
| `--timezone` | Casova zona (predvolene `auto`) | `Europe/Bratislava` |

## Porovnanie predikcia vs realita

Ak chces porovnat predikcne data s realnymi meraniami, pouzi skript v podpriecinku:

```powershell
python .\tests\compare_openmeteo.py --city Zilina --start-date 2026-03-01 --end-date 2026-03-02 --mode hourly --variables temperature_2m,cloud_cover
```

## Poznamka k cache

Kazde spustenie vytvori (alebo pouzije existujuci) subor `.cache.sqlite` v aktualnom adresari.
Cache je platna 1 hodinu - opakovane spustenia v tej istej hodine nevykonaju novy API request.
