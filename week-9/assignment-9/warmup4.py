"""Handle network errors and unsuccessful HTTP responses."""
import sys

import requests


def fetch_data(url):
    try:
        response = requests.get(url, timeout=10)
    except requests.exceptions.RequestException:
        print("Error: Could not reach the server. Check your connection and try again.")
        return

    if response.status_code != 200:
        print(f"Error: The server returned status code {response.status_code}.")
        return

    try:
        print("Response:", response.json())
    except ValueError:
        print("Error: The server did not return valid JSON.")


if __name__ == "__main__":
    url = (
        sys.argv[1]
        if len(sys.argv) > 1
        else "https://thisurldoesnotexist.example.com"
    )
    fetch_data(url)
