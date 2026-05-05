#!/usr/bin/env python3
"""Solcast fetcher: vyber dat podla miesta, intervalu a typu dat (output parameters)."""

from __future__ import annotations

import argparse
import csv
import os
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import urlencode

import requests

# Cesta k root priecinku projektu (o uroven vyssie ako tento subor).
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    # Umozni import zdielanych helperov z root priecinka projektu.
    sys.path.insert(0, str(ROOT_DIR))

from secrets_loader import get_secret

# Zakladna URL Solcast historickeho/predikcneho API.
SOLCAST_BASE_URL = "https://api.solcast.com.au/data/historic"
# Open-Meteo geocoding API pouzivame na preklad nazvu mesta na GPS suradnice.
GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
# Predvolene parametre, ktore sa stiahnu ak uzivatel nezada --output-parameters.
DEFAULT_OUTPUT_PARAMETERS = "ghi,dni,dhi,air_temp"


def parse_date(value: str) -> datetime:
    # Overi format datumu a vrati datetime objekt, alebo hodi ValueError.
    try:
        return datetime.strptime(value, "%Y-%m-%d")
    except ValueError as exc:
        raise ValueError(f"Neplatny datum '{value}', pouzi YYYY-MM-DD") from exc


def resolve_city_to_coords(city: str, timeout: int = 20) -> tuple[float, float, str]:
    # Prelozie nazov mesta na GPS suradnice pomocou Open-Meteo Geocoding API.
    # Vracia (latitude, longitude, rozliseny_nazov).
    params = {"name": city, "count": 1, "language": "sk", "format": "json"}
    resp = requests.get(GEOCODE_URL, params=params, timeout=timeout)
    resp.raise_for_status()
    payload = resp.json()
    results = payload.get("results") or []
    if not results:
        raise ValueError(f"Mesto '{city}' sa nenaslo.")

    # Berieme prvy (najrelevantnejsi) vysledok.
    best = results[0]
    return float(best["latitude"]), float(best["longitude"]), str(best.get("name", city))


def build_duration(start_date: str, end_date: str) -> str:
    # Solcast API vyzaduje trvanie intervalu vo formate ISO 8601 (napr. P3D = 3 dni).
    # Pocet dni je vratane start aj end dna, preto +1.
    start_dt = parse_date(start_date)
    end_dt = parse_date(end_date)
    if start_dt > end_dt:
        raise ValueError("start-date musi byt mensi alebo rovny end-date")
    days = (end_dt - start_dt).days + 1
    # Solcast ocakava ISO 8601 duration, napr. P3D.
    return f"P{days}D"


def build_request(
    latitude: float,
    longitude: float,
    start_date: str,
    end_date: str,
    output_parameters: list[str],
    data_type: str,
    api_key: str,
) -> tuple[str, dict]:
    # Zostavi finalnu URL a slovnik parametrov pre Solcast API request.
    # data_type urcuje endpoint, napr. radiation_and_weather alebo forecasts.
    url = f"{SOLCAST_BASE_URL}/{data_type}"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        # Cas je vzdy nastaveny na polnoc UTC pre konzistentnost.
        "start": f"{start_date}T00:00:00Z",
        "duration": build_duration(start_date, end_date),
        # output_parameters je CSV zoznam pozadovanych poloziek.
        "output_parameters": ",".join(output_parameters),
        "format": "json",
        "api_key": api_key,
    }
    return url, params


def fetch_prediction_data(
    latitude: float,
    longitude: float,
    start_date: str,
    end_date: str,
    output_parameters: list[str],
    data_type: str,
    api_key: str,
    timeout: int = 40,
) -> tuple[dict, str]:
    # Vykona HTTP GET request na Solcast API a vrati (json_payload, pouzita_url).
    # Pri chybe HTTP hodi RuntimeError s detailmi odpovede.
    url, params = build_request(
        latitude=latitude,
        longitude=longitude,
        start_date=start_date,
        end_date=end_date,
        output_parameters=output_parameters,
        data_type=data_type,
        api_key=api_key,
    )
    resp = requests.get(url, params=params, timeout=timeout)
    if resp.status_code != 200:
        raise RuntimeError(f"HTTP {resp.status_code}: {resp.text}")
    return resp.json(), resp.url


def payload_to_rows(payload: dict, output_parameters: list[str]) -> list[dict]:
    # Endpoint moze vratit estimated_actuals alebo forecasts podla typu requestu.
    records = payload.get("estimated_actuals") or payload.get("forecasts") or []
    rows: list[dict] = []
    for item in records:
        # Kazdy zaznam ma period_end (cas konca intervalu) a period (dlzka, napr. PT60M).
        row = {"date": item.get("period_end"), "period": item.get("period")}
        # Pridame vsetky pozadovane premenne pre dany casovy bod.
        for field in output_parameters:
            row[field] = item.get(field)
        rows.append(row)
    return rows


def print_rows(rows: list[dict]) -> None:
    # Vypise data ako zarovnanu textovu tabulku do stdout.
    if not rows:
        print("No data.")
        return

    headers = list(rows[0].keys())
    # Sirka stlpca = maximum z (dlzka nazvu stlpca, dlzka najdlhsej hodnoty).
    widths = {h: max(len(h), max(len(str(r.get(h, ""))) for r in rows)) for h in headers}
    print(" | ".join(f"{h:<{widths[h]}}" for h in headers))
    print("-+-".join("-" * widths[h] for h in headers))
    for row in rows:
        print(" | ".join(f"{str(row.get(h, '')):<{widths[h]}}" for h in headers))


def save_csv(rows: list[dict], output_path: str) -> Path:
    # Ulozi zoznam zaznamov do CSV suboru. Priecinka vytvori automaticky ak neexistuju.
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        # Prazdny subor pri nulovych datach, aby vystup vzdy existoval.
        out.write_text("", encoding="utf-8")
        return out

    headers = list(rows[0].keys())
    with out.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)
    return out


def parse_args() -> argparse.Namespace:
    # Definuje vsetky CLI argumenty skriptu.
    parser = argparse.ArgumentParser(description="Solcast: data podla miesta, intervalu a typu dat")
    # Lokacia: bud nazov mesta, alebo priamo GPS suradnice.
    parser.add_argument("--city", default="", help="Mesto, napr. Zilina")
    parser.add_argument("--lat", type=float, default=None, help="Latitude (volitelne)")
    parser.add_argument("--lon", type=float, default=None, help="Longitude (volitelne)")
    # Casovy interval, oba datumy su povinne.
    parser.add_argument("--start-date", required=True, help="Datum od vo formate YYYY-MM-DD")
    parser.add_argument("--end-date", required=True, help="Datum do vo formate YYYY-MM-DD")
    parser.add_argument(
        "--output-parameters",
        "--fields",
        default=DEFAULT_OUTPUT_PARAMETERS,
        dest="output_parameters",
        help="CSV zoznam parametrov, napr. ghi,dni,dhi,air_temp",
    )
    parser.add_argument(
        "--dataset-type",
        "--type",
        default="radiation_and_weather",
        dest="dataset_type",
        # Mozne hodnoty: radiation_and_weather, forecasts, atd. podla Solcast dokumentacie.
        help="Solcast endpoint typ, default radiation_and_weather",
    )
    parser.add_argument(
        "--api-key",
        # Priorita nacitania: argument > secrets.txt > ENV > prazdny string.
        default=get_secret(ROOT_DIR, "SOLCAST_API_KEY", os.getenv("SOLCAST_API_KEY", "")),
        help="API kluc (alebo hodnota zo secrets.txt/env SOLCAST_API_KEY)",
    )
    parser.add_argument("--output-csv", default="", help="Volitelny vystupny CSV subor")
    parser.add_argument("--dry-run", action="store_true", help="Len vypise request URL/parametre")
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    # Skontroluj validitu datumov a vypocitaj duration este pred geokodovanim.
    try:
        parse_date(args.start_date)
        parse_date(args.end_date)
        build_duration(args.start_date, args.end_date)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    # Rozdel CSV retazec parametrov na zoznam a odstran prazdne polozky.
    fields = [p.strip() for p in args.output_parameters.split(",") if p.strip()]
    if not fields:
        print("Musis zadat aspon jeden output parameter.", file=sys.stderr)
        return 2

    # Urcenie lokality: GPS suradnice maju prioritu pred nazvom mesta.
    if args.lat is not None and args.lon is not None:
        lat, lon = args.lat, args.lon
        location_label = f"{lat},{lon}"
    elif args.city.strip():
        # Preklad nazvu mesta na GPS cez Open-Meteo Geocoding API.
        try:
            lat, lon, resolved_name = resolve_city_to_coords(args.city.strip())
        except (requests.RequestException, ValueError) as exc:
            print(f"Chyba pri geokodovani: {exc}", file=sys.stderr)
            return 1
        location_label = resolved_name
    else:
        print("Zadaj --city alebo dvojicu --lat a --lon.", file=sys.stderr)
        return 2

    # API kluc je povinny pre realny request, nie pre dry-run.
    if not args.api_key and not args.dry_run:
        print("Chyba: zadaj --api-key alebo nastav SOLCAST_API_KEY", file=sys.stderr)
        return 2

    # Zostav URL a parametre (pouzivame aj v dry-run aj v realnom rezimu).
    req_url, req_params = build_request(
        latitude=lat,
        longitude=lon,
        start_date=args.start_date,
        end_date=args.end_date,
        output_parameters=fields,
        data_type=args.dataset_type,
        api_key=args.api_key or "YOUR_API_KEY",
    )

    if args.dry_run:
        # Dry-run nevola API, iba ukaze finalnu URL so vsetkymi parametrami.
        print("[dry-run] URL:")
        print(f"{req_url}?{urlencode(req_params)}")
        return 0

    # Realny API request - stiahneme data zo Solcastu.
    try:
        payload, request_url = fetch_prediction_data(
            latitude=lat,
            longitude=lon,
            start_date=args.start_date,
            end_date=args.end_date,
            output_parameters=fields,
            data_type=args.dataset_type,
            api_key=args.api_key,
        )
    except (requests.RequestException, RuntimeError) as exc:
        print(f"Chyba pri stahovani dat: {exc}", file=sys.stderr)
        return 1

    # Konvertuj JSON payload na zoznam riadkov pre vypis/CSV export.
    rows = payload_to_rows(payload, fields)

    print(f"Mesto: {location_label} (lat={lat}, lon={lon})")
    print(f"Obdobie: {args.start_date} -> {args.end_date}")
    print(f"Typ dat: {', '.join(fields)} | Dataset: {args.dataset_type} | Rezim: hourly")
    print(f"URL: {request_url}")
    print(f"Zaznamov: {len(rows)}")
    print_rows(rows)

    # Uloz do CSV iba ak uzivatel zadal --output-csv.
    if args.output_csv:
        out = save_csv(rows, args.output_csv)
        print(f"CSV ulozene: {out}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
