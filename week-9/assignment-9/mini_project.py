"""Country Explorer: load countries at startup, then search locally."""
import os

import requests


def clean_country(item):
    """Turn one nested API record into a simple dictionary."""
    names = item.get("names") or {}
    capitals = item.get("capitals") or []
    capital = "N/A"
    if capitals:
        capital = capitals[0].get("name") or "N/A"

    return {
        "name": names.get("common") or names.get("official") or "Unknown",
        "capital": capital,
        "region": item.get("region") or "N/A",
        "population": item.get("population") or 0,
    }


def fetch_countries():
    """Load every page once during startup, before displaying the menu."""
    api_key = os.environ.get("RESTCOUNTRIES_API_KEY", "").strip()
    if not api_key:
        raise ValueError("Set RESTCOUNTRIES_API_KEY before running this program.")

    url = "https://api.restcountries.com/countries/v5"
    headers = {"Authorization": f"Bearer {api_key}"}
    countries = []
    offset = 0

    while True:
        params = {
            "response_fields": "names.common,capitals,region,population",
            "limit": 100,
            "offset": offset,
        }
        response = requests.get(
            url, headers=headers, params=params, timeout=15
        )

        if response.status_code != 200:
            details = response.text.strip().replace(api_key, "[hidden]")
            raise ValueError(
                f"API request failed (HTTP {response.status_code}). "
                + (details or "The server returned no error details.")
            )

        data = response.json()["data"]
        if "_demo" in data:
            raise ValueError(
                "Use your personal API key. The demo key returns only sample data."
            )

        batch = data["objects"]
        for item in batch:
            countries.append(clean_country(item))

        # Free accounts receive at most 100 countries per page.
        # Finish loading the pages here; menu choices do not call the API.
        if not data.get("meta", {}).get("more", False):
            break
        if not batch:
            raise ValueError("The API returned an empty page before loading finished.")
        offset += len(batch)

    return countries


def search_by_name(countries, term):
    term = term.strip().casefold()
    if not term:
        return []
    return [
        country for country in countries
        if term in country["name"].casefold()
    ]


def filter_by_region(countries, region):
    region = region.strip().casefold()
    matches = [
        country for country in countries
        if country["region"].casefold() == region
    ]
    return sorted(matches, key=lambda country: country["population"], reverse=True)


def display_countries(countries):
    if not countries:
        print("No countries found.")
        return

    for country in countries:
        print(
            f"{country['name']} — Capital: {country['capital']} | "
            f"Region: {country['region']} | "
            f"Population: {country['population']:,}"
        )


def main():
    print("Loading countries...")
    try:
        countries = fetch_countries()
    except requests.exceptions.RequestException:
        print("Error: Could not reach the server. Check your connection and try again.")
        return
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        print(f"Error: {error}")
        return

    if not countries:
        print("No countries were returned. Please try again later.")
        return

    print(f"Loaded {len(countries)} countries.")

    while True:
        print("\n--- Country Explorer ---")
        print("1. Search by name")
        print("2. Filter by region")
        print("3. Quit")
        choice = input("Choose an option (1-3): ").strip()

        if choice == "1":
            term = input("Search: ").strip()
            if not term:
                print("Please enter part of a country name.")
                continue
            display_countries(search_by_name(countries, term))
        elif choice == "2":
            region = input("Region (Africa, Americas, Asia, Europe, Oceania): ").strip()
            if not region:
                print("Please enter a region name.")
                continue
            display_countries(filter_by_region(countries, region))
        elif choice == "3":
            print("Thanks for exploring. Goodbye!")
            break
        else:
            print("Please choose 1, 2, or 3.")


if __name__ == "__main__":
    main()
