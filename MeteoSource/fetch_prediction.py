"""Skript na ziskanie predikcnych dat z MeteoSource API."""

from __future__ import annotations

import argparse
import os
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
import requests

# Cesta k root priecinku projektu (o uroven vyssie ako tento subor).
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    # Umozni import zdielanych helperov (napr. secrets_loader) z root priecinka.
    sys.path.insert(0, str(ROOT_DIR))

from secrets_loader import get_secret

# Zakladna URL MeteoSource API - vsetky endpointy su pod touto cestou.
BASE_URL = "https://www.meteosource.com/api/v1"


def parse_date(value: str) -> str:
    """Validuj datum vo formate YYYY-MM-DD."""
    # Pokus o parsovanie - ak format nesedi, hodi ValueError s popisom.
    try:
        datetime.strptime(value, "%Y-%m-%d")
        return value
    except ValueError as exc:
        raise ValueError(f"Neplatny format datumu: {value}. Pouzi YYYY-MM-DD") from exc


def parse_args() -> argparse.Namespace:
    # Definuje vsetky CLI argumenty skriptu.
    parser = argparse.ArgumentParser(description="Ziskaj predikcne data z MeteoSource API.")
    # Nazov mesta je povinny - MeteoSource ho najprv prelozi na place_id.
    parser.add_argument("--city", required=True, help="Nazov mesta (napr. Zilina)")
    # Casovy interval - oba datumy su povinne.
    parser.add_argument("--start-date", required=True, help="Datum od (YYYY-MM-DD)")
    parser.add_argument("--end-date", required=True, help="Datum do (YYYY-MM-DD)")
    # Rezim urcuje, ci API vrati hodinove alebo denne zaznamy.
    parser.add_argument("--mode", choices=["hourly", "daily"], default="daily", help="Rezim: hourly alebo daily")
    # Predvolene sady premennych - uzivatel moze zadat vlastny CSV zoznam.
    parser.add_argument("--hourly", default="temperature,wind_speed,wind_direction,cloud_cover,precipitation_sum,pressure,humidity,dew_point,uv_index,visibility,feels_like,weather", help="Hodinove premenne (csv)")
    parser.add_argument("--daily", default="temperature,temperature_min,temperature_max,precipitation_sum,wind_speed,cloud_cover,pressure,humidity,uv_index,visibility,weather", help="Denne premenne (csv)")
    parser.add_argument(
        "--api-key",
        # Priorita nacitania: argument > secrets.txt > ENV > prazdny string.
        default=get_secret(ROOT_DIR, "METEOSOURCE_API_KEY", os.getenv("METEOSOURCE_API_KEY", "")),
        help="API kluc alebo hodnota zo secrets.txt/env METEOSOURCE_API_KEY",
    )
    parser.add_argument("--output-csv", default="", help="Volitelny vystupny CSV subor")
    parser.add_argument("--dry-run", action="store_true", help="Iba vypise URL bez stahovania dat")
    return parser.parse_args()


def find_place(city: str, api_key: str) -> tuple[str, str, float | None, float | None]:
    """Najde place_id pre mesto cez find_places endpoint."""
    # MeteoSource vyzaduje place_id namiesto nazvu mesta pre hlavne endpointy.
    url = f"{BASE_URL}/free/find_places"
    params = {
        "text": city,
        "key": api_key,
    }

    resp = requests.get(url, params=params, timeout=30)
    resp.raise_for_status()
    data = resp.json()

    # API vracia zoznam zhod - berieme prvu (najrelevantnejsiu).
    if not isinstance(data, list) or len(data) == 0:
        raise ValueError(f"Mesto '{city}' sa nepodarilo najst v MeteoSource.")

    place = data[0]
    place_id = place.get("place_id")
    name = place.get("name", city)
    # GPS suradnice su volitelne - nie vzdy su v odpovedi.
    lat = place.get("lat")
    lon = place.get("lon")

    return place_id, name, lat, lon


def fetch_daily_data(place_id: str, api_key: str) -> tuple[dict, str]:
    """Stiahne denne data pre mesto."""
    # Endpoint /free/point vracia data podla sekcie (daily alebo hourly).
    url = f"{BASE_URL}/free/point"
    params = {
        "place_id": place_id,
        "sections": "daily",
        "key": api_key,
    }

    # final_url pouzivame iba na logovanie - realna hodnota je v resp.url.
    final_url = requests.Request("GET", url, params=params).prepare().url or url
    resp = requests.get(url, params=params, timeout=30)
    resp.raise_for_status()
    return resp.json(), final_url


def fetch_hourly_data(place_id: str, api_key: str) -> tuple[dict, str]:
    """Stiahne hodinove data pre mesto."""
    url = f"{BASE_URL}/free/point"
    params = {
        "place_id": place_id,
        "sections": "hourly",
        "key": api_key,
    }

    final_url = requests.Request("GET", url, params=params).prepare().url or url
    resp = requests.get(url, params=params, timeout=30)
    resp.raise_for_status()
    return resp.json(), final_url


def extract_daily_rows(payload: dict, variables: list[str], start_date: str, end_date: str) -> list[dict]:
    """Extrakt denne riadky z payload."""
    rows: list[dict] = []
    daily = payload.get("daily", {})
    data_list = daily.get("data", [])

    for entry in data_list:
        dt = entry.get("day", "")
        # Filtrujeme zaznamy mimo zadaneho casoveho intervalu.
        if dt < start_date or dt > end_date:
            continue

        # Denne hodnoty su vnorene v all_day objekte.
        all_day = entry.get("all_day", {})
        row = {"date": dt}
        for var in variables:
            if var in all_day:
                row[var] = all_day.get(var)
            # Niektore premenne su hlbsie zanorene - rozbalime ich manualne.
            elif var == "wind_speed":
                row[var] = all_day.get("wind", {}).get("speed")
            elif var == "wind_direction":
                row[var] = all_day.get("wind", {}).get("angle")
            elif var == "cloud_cover":
                row[var] = all_day.get("cloud_cover", {}).get("total")
            elif var == "precipitation_sum":
                row[var] = all_day.get("precipitation", {}).get("total")
            elif var == "precipitation_type":
                row[var] = all_day.get("precipitation", {}).get("type")
            else:
                row[var] = all_day.get(var)
        rows.append(row)

    return rows


def extract_hourly_rows(payload: dict, variables: list[str], start_date: str, end_date: str) -> list[dict]:
    """Extrakt hodinove riadky z payload."""
    rows: list[dict] = []
    hourly = payload.get("hourly", {})
    data_list = hourly.get("data", [])

    for entry in data_list:
        dt_full = entry.get("date", "")  # Napr. "2025-09-24T09:00:00"
        if not dt_full:
            continue
        # Vyberi iba YYYY-MM-DD cast pre porovnanie s intervalom.
        dt = dt_full[:10]
        if dt < start_date or dt > end_date:
            continue

        # Pri hourly zaznamoch pouzivame plny datetime string ako kluc.
        row = {"date": dt_full}
        for var in variables:
            if var in entry:
                row[var] = entry.get(var)
            # Niektore premenne su zanorene v pod-objektoch.
            elif var == "wind_speed":
                row[var] = entry.get("wind", {}).get("speed")
            elif var == "wind_direction":
                row[var] = entry.get("wind", {}).get("angle")
            elif var == "cloud_cover":
                row[var] = entry.get("cloud_cover", {}).get("total")
            elif var == "precipitation_sum":
                row[var] = entry.get("precipitation", {}).get("total")
            elif var == "precipitation_type":
                row[var] = entry.get("precipitation", {}).get("type")
            else:
                row[var] = entry.get(var)
        rows.append(row)

    return rows


def print_stats(df: pd.DataFrame, variables: list[str]) -> None:
    """Vypocitaj a vypis statistiky pre numericke premenne."""
    print(f"\n{'=' * 80}")
    print("STATISTIKY")
    print(f"{'=' * 80}")

    if df.empty:
        print("Ziadne data pre vypocet statistik.")
        return

    for var in variables:
        if var not in df.columns:
            print(f"{var:30s} | stlpec neexistuje")
            continue

        # Konvertujeme na numericke hodnoty - nenumericke (napr. weather popis) ignorujeme.
        series = pd.to_numeric(df[var], errors="coerce").dropna()

        if series.empty:
            print(f"{var:30s} | bez numerickych hodnot")
            continue

        print(f"{var:30s} | Min={series.min():8.2f} | Max={series.max():8.2f} | Priemer={series.mean():8.2f}")


def main() -> int:
    args = parse_args()

    # Validuj datumy este pred akymkolvek sietovym volanim.
    try:
        start = parse_date(args.start_date)
        end = parse_date(args.end_date)
    except ValueError as exc:
        print(exc, file=sys.stderr)
        return 2

    if start > end:
        print("start-date musi byt mensie alebo rovne end-date.", file=sys.stderr)
        return 2

    # Vyber sadu premennych podla zvoleneho rezimu.
    if args.mode == "hourly":
        variables = [v.strip() for v in args.hourly.split(",") if v.strip()]
    else:
        variables = [v.strip() for v in args.daily.split(",") if v.strip()]

    if not variables:
        print("Musis zadat aspon jednu premennu.", file=sys.stderr)
        return 2

    # API kluc je povinny pre realny request, nie pre dry-run.
    if not args.api_key and not args.dry_run:
        print("Chyba: zadaj --api-key alebo nastav METEOSOURCE_API_KEY", file=sys.stderr)
        return 2

    if args.dry_run:
        # Dry-run: zostavi URL s placeholder place_id a vypise ju bez API volania.
        url = requests.Request(
            "GET",
            f"{BASE_URL}/free/point",
            params={"place_id": "YOUR_PLACE_ID", "sections": args.mode, "key": args.api_key or "YOUR_API_KEY"},
        ).prepare().url
        print("[dry-run] URL:")
        print(url)
        return 0

    # Dvojkrokovy proces: (1) preloz mesto na place_id, (2) stiahni data.
    try:
        place_id, city_name, lat, lon = find_place(args.city, args.api_key)

        if args.mode == "hourly":
            payload, request_url = fetch_hourly_data(place_id, args.api_key)
            rows = extract_hourly_rows(payload, variables, start, end)
        else:
            payload, request_url = fetch_daily_data(place_id, args.api_key)
            rows = extract_daily_rows(payload, variables, start, end)
    except Exception as exc:
        print(f"Chyba: {exc}", file=sys.stderr)
        return 1

    # Konvertuj zoznam riadkov na DataFrame pre jednoduchy vypis a statistiky.
    df = pd.DataFrame(rows)

    print(f"\n{'=' * 80}")
    print(f"PREDIKCNE DATA (MeteoSource): {city_name}")
    print(f"{'=' * 80}")
    if lat is not None and lon is not None:
        print(f"Suradnice: lat={lat}, lon={lon}")
    print(f"Obdobie: {start} az {end} | Zaznamov: {len(df)}")
    print(f"Rezim: {args.mode}")
    print(f"Premenne: {', '.join(variables)}")
    print(f"\n{request_url}\n")

    if df.empty:
        print("Ziadne data pre zadane obdobie.")
    else:
        print("Vsetky zaznamy:")
        print(df.to_string(index=False))
        print_stats(df, variables)

    # Uloz do CSV iba ak uzivatel zadal --output-csv.
    if args.output_csv:
        out = Path(args.output_csv)
        out.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(out, index=False)
        print(f"\nCSV ulozene: {out}")

    return 0

if __name__ == "__main__":
    raise SystemExit(main())