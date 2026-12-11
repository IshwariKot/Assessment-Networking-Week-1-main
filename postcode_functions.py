"""Functions that interact with the Postcode API."""
import os
import json
import requests as req


BASE_URL = "https://api.postcodes.io/postcodes"
CACHE_FILE = "./postcode_cache.json"


def load_cache() -> dict:
    """Loads the cache from a file and converts it from JSON to a dictionary."""
    if not os.path.exists(CACHE_FILE):
        return {}
    with open(CACHE_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_cache(cache: dict):
    """Saves the cache to a file as JSON"""
    with open(CACHE_FILE, "w", encoding="utf-8") as file:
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
    if postcode in cache:
        if "valid" in cache[postcode]:
            return cache[postcode]["valid"]

    url = f"{BASE_URL}/{postcode}/validate"
    results = fetch_data(url)

    if postcode not in cache:
        cache[postcode] = {}
    cache[postcode]["valid"] = results
    save_cache(cache)
    return results


def get_postcode_for_location(lat: float, long: float) -> str:
    """returns nearest postcode for lat and long"""
    if not isinstance(lat, float):
        raise TypeError("Function expects two floats.")
    if not isinstance(long, float):
        raise TypeError("Function expects two floats.")

    url = f"{BASE_URL}?lon={long}&lat={lat}"
    results = fetch_data(url)
    if not results:
        raise ValueError("No relevant postcode found.")

    return results[0]["postcode"]


def get_postcode_completions(postcode_start: str) -> list[str]:
    "returns possible combinations for the postcode start "
    if not isinstance(postcode_start, str):
        raise TypeError("Function expects a string.")
    cache = load_cache()
    if postcode_start in cache:
        if "completions" in cache[postcode_start]:
            return cache[postcode_start]["completions"]
    url = f"{BASE_URL}/{postcode_start}/autocomplete"
    results = fetch_data(url) or []
    if postcode_start not in cache:
        cache[postcode_start] = {}
    cache[postcode_start]["completions"] = results
    save_cache(cache)
    return results


def get_postcodes_details(postcodes: list[str]) -> dict:
    """returns postcode details"""
    if not isinstance(postcodes, list):
        raise TypeError("Function expects a list of strings.")

    for postcode in postcodes:
        if not isinstance(postcode, str):
            raise TypeError("Function expects a list of strings.")

    response = req.post(BASE_URL, json={"postcodes": postcodes}, timeout=10)

    if response.status_code != 200:
        raise req.RequestException("Unable to access API.")

    results = response.json()["result"]
    return results
