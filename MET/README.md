# MET Norway — Locationforecast 2.0

Skript na ziskanie **predikcnych dat** z MET Norway Locationforecast API.

- **Dokumentacia API:** https://api.met.no/doc/GettingStarted
- **Endpoint:** `https://api.met.no/weatherapi/locationforecast/2.0/complete`
- **Bez API kluca** — staci platny `User-Agent`
- **Pokrytie:** cely svet
- **Casovy rozsah:** ~9-10 dni dopredu od aktualneho datumu (nie historicke data)
- **Rozlisenie:** hodinove zaznamy (UTC)

---

## Poziadavky

```powershell
pip install requests
```

---

## Spustenie

```powershell
python MET/fetch_prediction.py --city <MESTO> --start-date <OD> --end-date <DO>
```

### Argumenty

| Argument | Povinny | Popis | Priklad |
|---|---|---|---|
| `--city` | yes | Nazov mesta | `Zilina`, `Bratislava` |
| `--start-date` | yes | Datum/cas od | `2026-03-30` alebo `2026-03-30T08:00` |
| `--end-date` | yes | Datum/cas do | `2026-04-02` alebo `2026-03-30T18:00` |
| `--variables` | no | Premenne oddelene ciarkou | `temperature_2m,cloud_cover` |
| `--altitude` | no | Nadmorska vyska v metroch | `350` |
| `--mode` | no | `hourly` alebo `daily` | `--mode daily` |
| `--dry-run` | no | Zobraz URL bez stiahnutia dat | — |

> Format datumu: `YYYY-MM-DD` alebo `YYYY-MM-DDTHH:MM`

---

## Priklady

**Zakladne pouzitie — Zilina, 3 dni:**
```powershell
python MET/fetch_prediction.py --city Zilina --start-date 2026-03-30 --end-date 2026-04-02
```

**Konkretny casovy usek v ten isty den:**
```powershell
python MET/fetch_prediction.py --city Bratislava --start-date 2026-03-30T06:00 --end-date 2026-03-30T18:00
```

**Vlastne premenne:**
```powershell
python MET/fetch_prediction.py --city Kosice --start-date 2026-03-30 --end-date 2026-04-01 --variables temperature_2m,cloud_cover,symbol_1h,precipitation_1h
```

**S nadmorskou vyskou:**
```powershell
python MET/fetch_prediction.py --city Zilina --start-date 2026-03-30 --end-date 2026-04-01 --altitude 350
```

**Denne agregovane data:**
```powershell
python MET/fetch_prediction.py --city Zilina --start-date 2026-03-30 --end-date 2026-04-02 --mode daily
```

**Dry-run (iba zobraz URL):**
```powershell
python MET/fetch_prediction.py --city Zilina --start-date 2026-03-30 --end-date 2026-04-01 --dry-run
```

---

## Dostupne premenne

| Premenna | Jednotka | Popis |
|---|---|---|
| `temperature_2m` | °C | Teplota vzduchu vo vyske 2 m |
| `cloud_cover` | % | Pokrytie oblohy oblakmi |
| `wind_speed` | m/s | Rychlost vetra |
| `wind_direction` | ° | Smer vetra |
| `wind_speed_gust` | m/s | Naraz vetra |
| `humidity` | % | Relativna vlhkost vzduchu |
| `pressure` | hPa | Atmosfericky tlak na hladine mora |
| `dew_point` | °C | Teplota rosneho bodu |
| `fog` | % | Plocha pokryta hmlou |
| `uv_index` | — | UV index (pri jasnej oblohe) |
| `precipitation_1h` | mm | Zrazky za nasledujucu 1 hodinu |
| `precipitation_6h` | mm | Zrazky za nasledujucich 6 hodin |
| `precipitation_12h` | mm | Zrazky za nasledujucich 12 hodin |
| `precipitation_prob_1h` | % | Pravdepodobnost zrazok (1h) |
| `thunder_prob_1h` | % | Pravdepodobnost hromobitia (1h) |
| `symbol_1h` | — | Pocasie (ikona) pre nasledujucu 1 hodinu |
| `symbol_6h` | — | Pocasie (ikona) pre nasledujucich 6 hodin |
| `symbol_12h` | — | Pocasie (ikona) pre nasledujucich 12 hodin |

> Predvolene premenne: `temperature_2m, cloud_cover, precipitation_1h, wind_speed, humidity`

---

## Vystup

Skript vypise:
1. **Najdene mesto** a jeho suradnice (geocoding cez OpenStreetMap Nominatim)
2. **Tabulku** hodinovych alebo dennych hodnot pre zvolene premenne
3. **Statistiky** — min, max, priemer pre kazdu premennu

```
Hladam mesto: Zilina...
Najdene: Zilina, okres Zilina, Zilinsky kraj, Slovensko
Suradnice: lat=49.2235, lon=18.7393

Stiahuvam predpoved z MET Norway...
Aktualizovane: 2026-03-30T13:16:12Z
Pocet hodinovych zaznamov celkovo: 93
Zaznamov v zadanom rozmezi: 36

================================================================
PREDIKCNE DATA (MET Norway): Zilina
================================================================
Cas (UTC)                   temperature_2m(celsius) cloud_cover(%) ...
------------------------------------------------------------------------
2026-03-30T13:00:00Z        7.2                     100.0          ...
...

================================================================
STATISTIKY
================================================================
  temperature_2m            Min=1.80  Max=8.10  Priemer=3.82
  cloud_cover               Min=83.60  Max=100.00  Priemer=98.35
```

---

## Poznamky

- Vsetky casy su v **UTC**
- MET Norway neposkytuje **historicke data** — pre historicke merania pouzi `Open-Meteo/fetch_reality.py`
- API nevyzaduje registraciu ani API kluc
- Pri rate limite (HTTP 429) skript automaticky pocka a zopakuje poziadavku
- Geocoding funguje pre mesta na celom svete
