"""Functions that interact with the Postcode API."""

import requests as req
import os
import json

CACHE_FILE = os.path.join(os.path.dirname(__file__), "./postcode_cache.json")


def load_cache() -> dict:
    """Loads the cache from a file and converts it from JSON to a dictionary."""
    if not os.path.exists(CACHE_FILE):
        return {}
    with open(CACHE_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_cache(cache: dict):
    """Saves the cache to a file as JSON"""
    with open(CACHE_FILE, "r", encoding="utf-8") as file:
        json.dump(cache, file)


def fetch_data(url: str):
    """Following DRY principle. makes a get request and returns the result from the API"""
    response = req.get(url, timeout=10)

    if response.status_code != 200:
        raise req.RequestException("Unable to access API.")

    results = response.json()["result"]
    return results


def validate_postcode(postcode: str) -> bool:
    """Checks if is a valid postcode"""
    if not isinstance(postcode, str):
        raise TypeError("Function expects a string.")
    cache = load_cache()
    url = f"https://api.postcodes.io/postcodes/{postcode}/validate"
    results = fetch_data(url)
    cache.setdefault(postcode, {})["valid"] = results
    save_cache(cache)
    return results


def get_postcode_for_location(lat: float, long: float) -> str:
    """returns nearest postcode for lat and long"""
    if not isinstance(lat, float):
        raise TypeError("Function expects two floats.")
    elif not isinstance(long, float):
        raise TypeError("Function expects two floats.")

    url = f"https://api.postcodes.io/postcodes?lon={long}&lat={lat}"
    results = fetch_data(url)
    if not results:
        raise ValueError("No relevant postcode found.")

    return results[0]["postcode"]


def get_postcode_completions(postcode_start: str) -> list[str]:
    "returns possible combinations for the postcode start "
    if not isinstance(postcode_start, str):
        raise TypeError("Function expects a string.")
    cache = load_cache()
    if postcode_start in cache and "completions" in cache[postcode_start]:
        return cache[postcode_start]["completions"]
    url = f"https://api.postcodes.io/postcodes/{postcode_start}/autocomplete"
    results = fetch_data(url) or []
    cache.setdefault(postcode_start, {})["completions"] = results
    save_cache(cache)
    return results


def get_postcodes_details(postcodes: list[str]) -> dict:
    """returns postcode details"""
    if not isinstance(postcodes, list):
        raise TypeError("Function expects a list of strings.")

    for postcode in postcodes:
        if not isinstance(postcode, str):
            raise TypeError("Function expects a list of strings.")

    url = f"https://api.postcodes.io/postcodes"

    response = req.post(url, json={"postcodes": postcodes}, timeout=10)

    if response.status_code != 200:
        raise req.RequestException("Unable to access API.")

    results = response.json()["result"]
    return results
