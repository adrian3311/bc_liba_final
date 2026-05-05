# SHMU climate-now downloader

Skript `fetch_prediction.py` stahuje SHMU JSON subory z adresara:

- `https://opendata.shmu.sk/meteorology/climate/now/data/YYYYMMDD/`

Format nazvu suboru:

- `<type> - YYYY-MM-DD HH-MM-SS.json`
- priklad: `aws1min - 2026-02-27 00-05-00.json`

## Instalacia

```powershell
pip install -r SHMU/requirements.txt
```

## Co skript robi

- najde `ind_kli` stanice podla mesta cez `ms.pdf`
- pre kazdu hodinu vyberie jeden SHMU JSON subor (`--type`, default `aws1min`)
- vypise bud jednu hodnotu (`--field`), viac hodnot (`--fields`) alebo cely record (`--record`)
- stiahnute JSON uklada do `SHMU/downloadsNow/YYYYMMDD/<type>/`

Nazov mesta je tolerantny na diakritiku, takze funguje napriklad:

- `Zilina`
- `Žilina`

## Zakladne pouzitie

Jedno pole pre jeden den:

```powershell
python SHMU/fetch_prediction.py --date 2026-03-03 --city Zilina --field t --insecure
```

Viac poli naraz:

```powershell
python SHMU/fetch_prediction.py --date 2026-03-03 --city Zilina --fields t,vlh_rel,zra_uhrn --insecure
```

Cely record pod danym `ind_kli`:

```powershell
python SHMU/fetch_prediction.py --date 2026-03-03 --city Zilina --record --insecure
```

## Interval datumov

```powershell
python SHMU/fetch_prediction.py --start-date 2026-03-03 --end-date 2026-03-05 --city Zilina --field t --insecure
```

Alias verzia toho isteho:

```powershell
python SHMU/fetch_prediction.py --miesto Zilina --od 2026-03-03 --do 2026-03-05 --typ-dat t --insecure
```

## Uzitocne prepinace

Zoznam klucov dostupnych v recorde:

```powershell
python SHMU/fetch_prediction.py --date 2026-03-03 --city Zilina --list-fields --insecure
```

Iba vypis URL bez stahovania:

```powershell
python SHMU/fetch_prediction.py --date 2026-03-03 --city Zilina --field t --dry-run --insecure
```

Zmena dataset typu (ak je dostupny iny typ suborov):

```powershell
python SHMU/fetch_prediction.py --date 2026-03-03 --city Zilina --field t --type aws1min --insecure
```

Vlastny vystupny adresar pre JSON subory:

```powershell
python SHMU/fetch_prediction.py --date 2026-03-03 --city Zilina --field t --output-dir SHMU/custom_downloads --insecure
```

## SSL problem vo Windows/Python

Ak lokalne pada certifikat pri HTTPS, docasne pouzi:

```powershell
python SHMU/fetch_prediction.py --date 2026-03-03 --city Zilina --field t --insecure
```

## Vystup

Skript vypisuje riadky v tvare:

- `YYYY-MM-DD HH:MM | minuta=... | t=...`
- alebo `... | record={...}` pri `--record`

JSON subory sa ukladaju defaultne do:

- `SHMU/downloadsNow/YYYYMMDD/<type>/`
