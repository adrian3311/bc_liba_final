# MariaDB setup

Tento priecinok pripravi **jednu MariaDB databazu** so **6 tabulkami** pre providery pocasia:

- `openmeteo_data`
- `visualcrossing_data`
- `met_data`
- `meteosource_data`
- `shmu_data`
- `solcast_data`

## Co sa vytvori

Skript vytvori jednu databazu a 6 tabuliek s rovnakou praktickou strukturou:

- mesto (`city`) a resolved nazov (`resolved_city`)
- granularita (`hourly`/`daily`)
- typ dat (`prediction`/`reality`)
- cas predikcie (`forecast_for`)
- suradnice (`latitude`, `longitude`)
- spolocne pocasiove stlpce pouzivane v appke
- `raw_payload` pre ulozenie povodneho API zaznamu
- indexy + unique kluc proti duplicitnym importom

## Subory

- `schema.sql` - SQL schema databazy a tabuliek
- `init_db.py` - Python skript, ktory schema.sql vykona
- `requirements.txt` - Python zavislost pre MariaDB pripojenie

## Instalacia zavislosti

```powershell
python -m pip install -r "C:\Users\adoli\Documents\bc_liba_final\MariaDB\requirements.txt"
```

## Quick start

Ak MariaDB bezi lokalne a pouzivatel `root` sa vie pripojit:

```powershell
python "C:\Users\adoli\Documents\bc_liba_final\MariaDB\init_db.py" --host 127.0.0.1 --port 3306 --user root --password "" --database weather_viewer
```

## Pouzitie cez secrets.txt / env

`init_db.py` cita hodnoty v poradi:

1. CLI argumenty (`--host`, `--port`, ...)
2. `secrets.txt` cez `secrets_loader.py`
3. env premenne
4. default hodnoty v skripte

Podporovane kluce:

- `MARIADB_HOST`
- `MARIADB_PORT`
- `MARIADB_USER`
- `MARIADB_PASSWORD`
- `MARIADB_DATABASE`

Priklad env v PowerShell:

```powershell
$env:MARIADB_HOST = "127.0.0.1"
$env:MARIADB_PORT = "3306"
$env:MARIADB_USER = "root"
$env:MARIADB_PASSWORD = ""
$env:MARIADB_DATABASE = "weather_viewer"
python "C:\Users\adoli\Documents\bc_liba_final\MariaDB\init_db.py"
```

## Hlavne stlpce tabuliek

Kazda provider tabulka obsahuje zdielane stlpce, aby sa data dali jednoducho porovnavat:

- `city`, `resolved_city`, `station_id`
- `granularity`, `data_kind`, `forecast_for`
- `latitude`, `longitude`, `timezone_name`, `unit_system`
- teploty/zrazky/vietor/tlak/vlhkost a dalsie spolocne metriky
- `raw_payload`

## Poznamky

- `forecast_for` je zamyslany pre UTC timestampy
- `granularity` ma byt `hourly` alebo `daily`
- `data_kind` je najcastejsie `prediction`; pre SHMU realne data moze byt `reality`
- tento krok vytvara len strukturu DB; import dat robi samostatny fetch skript
