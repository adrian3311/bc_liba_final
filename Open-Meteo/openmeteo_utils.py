"""
Spolocne utility funkcie pre Open-Meteo skripty.
Pouzivaju ich: fetch_prediction.py, fetch_reality.py aj tests/compare_openmeteo.py.
"""

from typing import Tuple, cast

import openmeteo_requests
import pandas as pd
import requests_cache
from requests import Session
from retry_requests import retry

# Open-Meteo Geocoding API - preklad nazvu mesta na GPS suradnice (zdarma, bez kluca).
GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"


def create_client() -> Tuple[openmeteo_requests.Client, requests_cache.CachedSession]:
    """Vytvori Open-Meteo klienta s HTTP cache a automatickym retry."""
    # SQLite cache ulozi odpovede na 1 hodinu (3600s) - stiahnutie sa nevola opakovane.
    # Subor .cache.sqlite sa vytvori v aktualnom pracovnom adresari.
    cache_session = requests_cache.CachedSession(".cache", expire_after=3600)
    # Retry obaluje cache session - pri chybe siete sa pokusi az 5x s narastajucim oneskorenim.
    retry_session = retry(cache_session, retries=5, backoff_factor=0.2)
    # openmeteo_requests.Client potrebuje standardnu requests.Session - pretypujeme cez cast.
    client = openmeteo_requests.Client(session=cast(Session, retry_session))
    return client, retry_session


def resolve_city_to_coords(http_session, city: str) -> Tuple[float, float, str]:
    """Geokoduje mesto na GPS suradnice pomocou Open-Meteo Geocoding API."""
    response = http_session.get(
        GEOCODING_URL,
        params={
            "name": city,
            "count": 1,       # Berieme iba prvy (najrelevantnejsi) vysledok.
            "language": "en",
            "format": "json"
        },
        timeout=30,
    )
    response.raise_for_status()
    data = response.json()
    results = data.get("results")

    if not results or len(results) == 0:
        raise ValueError(f"Mesto '{city}' sa nepodarilo najst v Open-Meteo geokodingu.")

    first = results[0]
    lat = first.get("latitude")
    lon = first.get("longitude")
    name = first.get("name", city)
    country = first.get("country", "")
    # admin1 = kraj/stat - pridame len ak sa lisi od nazvu mesta.
    admin1 = first.get("admin1", "")

    # Zostavi citatelny nazov: "Zilina, Zilinsky kraj, Slovakia"
    parts = [name]
    if admin1 and admin1 != name:
        parts.append(admin1)
    if country:
        parts.append(country)
    resolved_name = ", ".join(parts)

    return lat, lon, resolved_name


def response_to_dataframe(response, variables: list[str], mode: str = "hourly") -> pd.DataFrame:
    """Konvertuje Open-Meteo odpoved na pandas DataFrame pre hourly alebo daily rezim."""
    # Vyber spravnu sekciu odpovede podla rezimu.
    if mode == "hourly":
        section = response.Hourly()
    elif mode == "daily":
        section = response.Daily()
    else:
        raise ValueError(f"Neznamy rezim: {mode}")

    # Pocet casovych bodov zistime z prvej premennej (vsetky maju rovnaku dlzku).
    if len(variables) > 0:
        num_points = len(section.Variables(0).ValuesAsNumpy())
    else:
        num_points = 0

    # Zostavi casovu os v UTC na zaklade Unix timestamp a intervalu medzi hodnotami.
    date_utc = pd.date_range(
        start=pd.to_datetime(section.Time(), unit="s", utc=True),
        periods=num_points,
        freq=pd.Timedelta(seconds=section.Interval()),
    )

    # timezone_name moze prist ako bytes (protobuf) - dekodujeme na string.
    timezone_name = response.Timezone()
    if isinstance(timezone_name, bytes):
        timezone_name = timezone_name.decode("utf-8", errors="ignore")

    try:
        # Preved UTC cas na lokalnu casovu zonu a odstran timezone info pre pandas.
        date_local = date_utc.tz_convert(timezone_name).tz_localize(None)
    except Exception:
        # Fallback: ak konverzia zlyhá (neznama zona), pouzijeme manualne UTC offset.
        date_local = (date_utc + pd.to_timedelta(response.UtcOffsetSeconds(), unit="s")).tz_localize(None)

    # Pri daily rezime je prehladnejsi len datum bez casu (00:00:00 by matalo).
    if mode == "daily":
        date_local = pd.to_datetime(date_local.date)

    data = {"date": date_local}

    # Pridaj kazdu premennu do slovnika - poradie musi zodpovedat poradi v requeste.
    for idx, variable_name in enumerate(variables):
        values = section.Variables(idx).ValuesAsNumpy()
        if len(values) != len(date_local):
            raise ValueError(
                f"Nesedi pocet timestampov ({len(date_local)}) a hodnot pre '{variable_name}' ({len(values)})."
            )
        data[variable_name] = values

    return pd.DataFrame(data=data)
