# Weather Viewer app (App)

Tento priecinok obsahuje hlavne Streamlit UI v `App/app.py`.
Appka nacitava data z providerov:

- `Open-Meteo/`
- `Visual-Crossing/`
- `MET/`
- `MeteoSource/`
- `SHMU/`
- `Solcast/`

## Ako appka funguje

`App/app.py` robi tieto kroky:

1. dynamicky nacita provider moduly z ich priecinkov
2. precita API kluce/DB nastavenie cez `secrets_loader.py`
3. pre kazdeho providera sa pokusi nacitat data (API + DB fallback)
4. data uklada do MariaDB v jednotnom schema (ak je DB zapnuta)
5. zobrazi tabulky, grafy a metriky porovnania

Poznamka: priecinok `Open-Meteo` ma pomlcku, preto je nacitanie modulu cez `importlib` z cesty suboru.

## Instalacia

Odporucane je instalovat root zavislosti:

```powershell
python -m pip install -r "C:\Users\adoli\Documents\bc_liba_final\requirements.txt"
```

Alternativa (len app zavislosti):

```powershell
python -m pip install -r "C:\Users\adoli\Documents\bc_liba_final\App\requirements.txt"
```

## Spustenie

Najjednoduchsie z root projektu:

```powershell
python "C:\Users\adoli\Documents\bc_liba_final\main.py"
```

Priame spustenie Streamlit appky:

```powershell
python -m streamlit run "C:\Users\adoli\Documents\bc_liba_final\App\app.py"
```

## Rychly syntax test

```powershell
python -m py_compile "C:\Users\adoli\Documents\bc_liba_final\App\app.py"
```

## Poznamka k porovnani

V rezime `both` sa porovnavaju iba timestampy, kde existuju data v oboch datasetoch.
Ak premenna nema prekryv predikcia vs realita, metriky pre nu nebudu vypocitane.
