# weather-forecast-collector

Collect daily weather forecast for a list of cities and save it to csv.

I made this for checking weather for a few places at once without opening many pages. It uses the public Open Meteo api so no api key is needed.

## What it saves

Each row has city, country and date with max temperature, min temperature, rain and wind speed for that day.

## How to use

Put one city name per line in `cities.txt`. Lines starting with `#` are ignored.

Run it like this:

```bash
python3 collect_weather.py --days 7 --output weather.csv
```

You can also use your own city file:

```bash
python3 collect_weather.py --cities my_cities.txt --days 3 --output result.csv
```

Days can be from 1 to 16. If a city name is wrong the script prints a skip message and keeps going with the other cities. Duplicate city names are collected only once.

## Files

- `collect_weather.py` is the main script
- `cities.txt` is a small sample city list
- `sample_weather.csv` is sample output from a real run

Only Python standard library is used so there is nothing extra to install.
