import os

import requests

api_key = os.environ.get("RESTCOUNTRIES_API_KEY")

if not api_key:
    raise SystemExit("No API key found. Set RESTCOUNTRIES_API_KEY first.")

url = (
    "https://api.restcountries.com/countries/v5/region/Europe"
    "?response_fields=names.common,population"
)
headers = {"Authorization": f"Bearer {api_key}"}

response = requests.get(url, headers=headers, timeout=10)

if response.status_code != 200:
    print("API details:", response.text.replace(api_key, "[hidden]"))
    raise SystemExit(f"Request failed. Status code: {response.status_code}")

countries = response.json()["data"]["objects"]

for country in countries[:10]:
    print(country["names"]["common"])
