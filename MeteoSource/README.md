# MeteoSource - Navod na obsluhu

Skript na stiahnutie meteorologickych predpovedí z MeteoSource API.

## Co potrebujes

1. **Python 3.8+**
2. **API kluc** od MeteoSource (nastav cez `secrets.txt` alebo env premennu)
3. **Kniznicy** - instaluj:

```powershell
pip install -r MeteoSource\requirements.txt
```

## Ako sa to spusta

Otvor Terminal v PyCharm (`Alt+F12`) a spusti prikaz:

```powershell
python MeteoSource/fetch_prediction.py --city MESTO --start-date DATUM_OD --end-date DATUM_DO --api-key YOUR_API_KEY
```

### Priklad - Denne data pre Zilinu

```powershell
python MeteoSource/fetch_prediction.py --city Zilina --start-date 2026-03-25 --end-date 2026-03-30 --api-key YOUR_API_KEY
```

Skript vypise:
- Mesto a GPS suradnice
- Tabulku s dennymi udajmi
- Statistiky (Min, Max, Priemer)

### Priklad - Hodinove data

```powershell
python MeteoSource/fetch_prediction.py --city Zilina --start-date 2026-03-25 --end-date 2026-03-26 --mode hourly --api-key YOUR_API_KEY
```

## Hlavne argumenty

| Argument | Co to robi | Priklad |
|----------|-----------|---------|
| `--city` | Mesto, ktore chces | `--city Zilina` |
| `--start-date` | Datum od (YYYY-MM-DD) | `--start-date 2026-03-25` |
| `--end-date` | Datum do (YYYY-MM-DD) | `--end-date 2026-03-30` |
| `--mode` | `daily` alebo `hourly` | `--mode daily` (predvolene) |
| `--api-key` | Tvoj API kluc | `--api-key YOUR_API_KEY` |

## Vyber udajov (premennych)

### Denne data (`--daily`)

```powershell
--daily temperature,temperature_min,temperature_max,precipitation_sum,wind_speed,cloud_cover
```

**Moznosti:**
- `temperature` — priemerna teplota v °C
- `temperature_min` — najchladnejsie v den
- `temperature_max` — najteplejsie v den
- `precipitation_sum` — kolko zaprdsi (mm)
- `wind_speed` — sila vetra (m/s)
- `cloud_cover` — oblacnost v %

**Priklad - Len teploty:**
```powershell
python MeteoSource/fetch_prediction.py --city Zilina --start-date 2026-03-25 --end-date 2026-03-30 --daily temperature,temperature_min,temperature_max --api-key YOUR_API_KEY
```

### Hodinove data (`--hourly`)

```powershell
--hourly temperature,wind_speed,cloud_cover,precipitation_sum
```

**Priklad - Teplota a vietor kazdu hodinu:**
```powershell
python MeteoSource/fetch_prediction.py --city Zilina --start-date 2026-03-25 --end-date 2026-03-26 --mode hourly --hourly temperature,wind_speed --api-key YOUR_API_KEY
```

## Dalsie moznosti

### Uloz vysledok do CSV suboru

```powershell
python MeteoSource/fetch_prediction.py --city Zilina --start-date 2026-03-25 --end-date 2026-03-30 --output-csv output.csv --api-key YOUR_API_KEY
```

Data sa ulozia do `output.csv` - otvoris ho cez Excel alebo Calc.

### Testuj bez API volania (dry-run)

Ak chces skontrolovat URL bez stiahnutia dat:

```powershell
python MeteoSource/fetch_prediction.py --city Zilina --start-date 2026-03-25 --end-date 2026-03-30 --dry-run
```

## Kombinacie (Komplexnejsie prikazy)

### 1. Teplota + zrazky, export do CSV

```powershell
python MeteoSource/fetch_prediction.py --city Bratislava --start-date 2026-03-20 --end-date 2026-03-25 --daily temperature,precipitation_sum --output-csv bratislava.csv --api-key YOUR_API_KEY
```

### 2. Hodinove - vietor a oblacnost

```powershell
python MeteoSource/fetch_prediction.py --city Zilina --start-date 2026-03-25 --end-date 2026-03-25 --mode hourly --hourly wind_speed,cloud_cover --api-key YOUR_API_KEY
```

### 3. Ine mesta

```powershell
python MeteoSource/fetch_prediction.py --city Prague --start-date 2026-03-25 --end-date 2026-03-30 --api-key YOUR_API_KEY
```

(Funguje s lubovol'nym mestom - zadaj nazov v anglictine)

## Skratenie - Vynechaj API kluc v prikaze

Ak nechces pisat kluc zakazdom, nastav env premennu alebo `secrets.txt`:

```powershell
$env:METEOSOURCE_API_KEY="YOUR_API_KEY"
```

Teraz staci:
```powershell
python MeteoSource/fetch_prediction.py --city Zilina --start-date 2026-03-25 --end-date 2026-03-30
```

## Co dostanes ako vysledok

Skript vypise do konzoly:

```
================================================================================
PREDIKCNE DATA (MeteoSource): Zilina
================================================================================
Suradnice: lat=48.7411, lon=18.7481
Obdobie: 2026-03-25 az 2026-03-30 | Zaznamov: 6
Rezim: daily
Premenne: temperature, temperature_min, temperature_max

Vsetky zaznamy:
date         temperature  temperature_min  temperature_max
2026-03-25      12.50            9.20             15.80
...

================================================================================
STATISTIKY
================================================================================
temperature                    | Min=   11.80 | Max=   13.50 | Priemer=   12.80
```

## Sprava chyb

Ak skript napise chybu:

- **"Mesto sa nenaslo"** - skus iny nazov mesta alebo skontroluj kluc
- **"Chyba: 401 Unauthorized"** - API kluc je nespravny
- **"Ziadne data"** - datum je v buducnosti alebo prilis daleko

## Zhrnutie

**Najjednoduchsi prikaz:**
```powershell
python MeteoSource/fetch_prediction.py --city Zilina --start-date 2026-03-25 --end-date 2026-03-30 --api-key YOUR_API_KEY
```

**Viac moznosti:** kombinuj `--mode`, `--daily`/`--hourly`, `--output-csv` podla potreby.
