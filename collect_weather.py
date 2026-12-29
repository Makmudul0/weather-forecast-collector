import argparse
import csv
import json
import sys
import time
import urllib.parse
import urllib.request


GEO_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


def get_json(url, params):
    full_url = url + "?" + urllib.parse.urlencode(params)
    last_error = None
    for attempt in range(3):
        try:
            request = urllib.request.Request(full_url, headers={"User-Agent": "weather collector"})
            with urllib.request.urlopen(request, timeout=20) as response:
                return json.loads(response.read().decode("utf-8"))
        except Exception as error:
            last_error = error
            time.sleep(2 * (attempt + 1))
    raise last_error


def find_city(name):
    data = get_json(GEO_URL, {"name": name, "count": 1, "language": "en", "format": "json"})
    results = data.get("results") or []
    if not results:
        return None
    return results[0]


def get_forecast(place, days):
    params = {
        "latitude": place["latitude"],
        "longitude": place["longitude"],
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,wind_speed_10m_max",
        "timezone": "auto",
        "forecast_days": days,
    }
    return get_json(FORECAST_URL, params)


def main():
    parser = argparse.ArgumentParser(description="Collect daily weather forecast for a list of cities")
    parser.add_argument("--cities", default="cities.txt", help="text file with one city name per line")
    parser.add_argument("--output", default="weather.csv", help="csv file to save")
    parser.add_argument("--days", type=int, default=7, help="forecast days to collect")
    args = parser.parse_args()

    with open(args.cities, encoding="utf-8") as f:
        cities = [line.strip() for line in f if line.strip() and not line.strip().startswith("#")]

    if args.days < 1 or args.days > 16:
        print("days must be between 1 and 16")
        return 2

    rows = []
    seen = set()
    for city in cities:
        key = city.lower()
        if key in seen:
            continue
        seen.add(key)
        try:
            place = find_city(city)
        except Exception as error:
            print(f"skip {city}: {error}")
            continue
        if place is None:
            print(f"skip {city}: city not found")
            continue
        try:
            forecast = get_forecast(place, args.days)
        except Exception as error:
            print(f"skip {city}: {error}")
            continue
        daily = forecast["daily"]
        for i, date in enumerate(daily["time"]):
            rows.append({
                "city": place["name"],
                "country": place.get("country", ""),
                "date": date,
                "temp_max_c": daily["temperature_2m_max"][i],
                "temp_min_c": daily["temperature_2m_min"][i],
                "rain_mm": daily["precipitation_sum"][i] if daily["precipitation_sum"][i] is not None else "",
                "wind_kmh": daily["wind_speed_10m_max"][i] if daily["wind_speed_10m_max"][i] is not None else "",
            })
        print(f"{place['name']}: {len(daily['time'])} days")
        time.sleep(0.5)

    if not rows:
        print("no rows collected")
        return 1

    fields = ["city", "country", "date", "temp_max_c", "temp_min_c", "rain_mm", "wind_kmh"]
    with open(args.output, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    print(f"saved {len(rows)} rows to {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
