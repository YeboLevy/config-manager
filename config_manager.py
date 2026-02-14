# =============================================================================
# config_manager.py — A practical JSON config manager
# =============================================================================
#
# WHY JSON MATTERS FOR APIS
# ─────────────────────────
# JSON (JavaScript Object Notation) is the universal data format for the web.
# Almost every API you'll ever work with sends and receives data in JSON.
#
# Example — what a real API response looks like:
#
#   GET https://api.weather.com/current?city=London
#
#   Response (JSON text, sent over HTTP):
#   {
#       "city": "London",
#       "temperature": 15.2,
#       "unit": "celsius",
#       "conditions": ["cloudy", "windy"],
#       "forecast": {
#           "tomorrow": "rainy",
#           "confidence": 0.87
#       }
#   }
#
# Python reads that raw text string and converts it into a real dict/list
# you can work with in your code — that's what json.loads() does.
# When you SEND data to an API, json.dumps() converts your dict back to text.
#
# JSON supports these data types (and their Python equivalents):
#   JSON string   →  Python str         "hello"
#   JSON number   →  Python int/float   42 or 3.14
#   JSON boolean  →  Python bool        true → True, false → False
#   JSON null     →  Python None        null → None
#   JSON array    →  Python list        [1, 2, 3]
#   JSON object   →  Python dict        {"key": "value"}
#
# This config manager shows all of these in a real use case:
# reading/writing app settings to a local config.json file.
# =============================================================================

import json
import os

# The file where settings will be stored on disk.
# JSON files are just plain text — you can open them in any text editor.
CONFIG_FILE = "config.json"

# DEFAULT_SETTINGS is a normal Python dict.
# Notice it uses all the JSON-compatible types:
#   - strings, booleans, a dict nested inside a dict, and a list
# When we save this to a file, json.dump() turns it into JSON text.
DEFAULT_SETTINGS = {
    "user_name": "Guest",
    "preferred_language": "English",
    "theme": "dark",                        # string — only "dark" or "light"
    "notifications": {                       # nested dict → JSON object
        "email": True,                       # bool → JSON true/false
        "push": True,
        "weekly_digest": False
    },
    "folder_paths": {                        # nested dict → JSON object
        "downloads": "~/Downloads",
        "documents": "~/Documents",
        "projects": "~/Projects"
    },
    "recent_files": [],                      # list → JSON array (empty for now)
    "font_size": 14                          # int → JSON number
}


# =============================================================================
# CORE FUNCTIONS
# =============================================================================

def create_config():
    """
    Writes the default settings to config.json.

    json.dump() does two things:
      1. Converts the Python dict → JSON-formatted text string
      2. Writes that text to the file object

    The 'indent=4' argument makes the JSON human-readable (pretty-printed).
    Without it, everything would be on one line — valid JSON, but hard to read.
    """
    with open(CONFIG_FILE, "w") as file:
        json.dump(DEFAULT_SETTINGS, file, indent=4)

    print(f"Config file created: {CONFIG_FILE}")
    print("Default settings have been written.")


def load_config():
    """
    Reads config.json from disk and returns it as a Python dict.

    json.load() does the reverse of json.dump():
      1. Reads the raw text from the file
      2. Parses JSON text → Python dict/list/str/int/bool/None

    After this function, you have a real Python dict — not text.
    You can access values with dict["key"] just like any other dict.
    """
    if not os.path.exists(CONFIG_FILE):
        print(f"No config file found. Creating defaults...")
        create_config()

    with open(CONFIG_FILE, "r") as file:
        # json.load() reads the file and returns a Python object
        settings = json.load(file)

    return settings


def save_config(settings):
    """
    Saves a Python dict back to config.json, overwriting the old file.

    This is the same pattern used when sending data TO an API:
      - json.dumps(my_dict) → converts to JSON string for the HTTP request body
    Here we write to a file instead, but the conversion is identical.
    """
    with open(CONFIG_FILE, "w") as file:
        json.dump(settings, file, indent=4)


def update_setting(key, value):
    """
    Updates a single top-level setting and saves the file.

    'key' is a string like "theme" or "user_name".
    'value' can be any JSON-compatible Python type.

    This is a common API pattern too: fetch current state, modify one field,
    send the updated object back. Here we do: load → modify → save.
    """
    settings = load_config()

    if key not in settings:
        print(f"Unknown setting: '{key}'")
        print(f"Valid settings: {list(settings.keys())}")
        return

    old_value = settings[key]
    settings[key] = value
    save_config(settings)
    print(f"Updated '{key}': {old_value!r} → {value!r}")


def update_nested_setting(section, key, value):
    """
    Updates a setting inside a nested dict (like notifications or folder_paths).

    JSON objects can be nested arbitrarily deep — APIs do this constantly.
    For example, a GitHub API user object nests plan → { private_repos: 9000 }.
    Here we support one level of nesting: settings[section][key].
    """
    settings = load_config()

    if section not in settings:
        print(f"Unknown section: '{section}'")
        return

    if not isinstance(settings[section], dict):
        print(f"'{section}' is not a nested section — use update_setting() instead.")
        return

    if key not in settings[section]:
        print(f"Unknown key '{key}' in section '{section}'")
        print(f"Valid keys: {list(settings[section].keys())}")
        return

    old_value = settings[section][key]
    settings[section][key] = value
    save_config(settings)
    print(f"Updated '{section}.{key}': {old_value!r} → {value!r}")


def reset_to_defaults():
    """
    Overwrites config.json with the original DEFAULT_SETTINGS dict.

    Because DEFAULT_SETTINGS is a Python dict defined at the top of this file,
    it never changes — it's our source of truth for "factory defaults".
    """
    create_config()
    print("All settings have been reset to defaults.")


def show_settings():
    """
    Loads settings and prints them in a readable format.

    json.dumps() is used here for display only — it converts the Python dict
    to a nicely indented JSON string so we can print it. This is the same
    string format APIs transmit over the network.
    """
    settings = load_config()

    print()
    print("=" * 50)
    print("  CURRENT SETTINGS")
    print("=" * 50)

    # json.dumps() (note the 's' — dumps to a String, not a file)
    # converts the dict to a pretty-printed JSON string for display.
    # This is exactly what an API response body looks like in your terminal.
    formatted = json.dumps(settings, indent=4)
    print(formatted)
    print("=" * 50)
    print()


def show_api_example():
    """
    Demonstrates the JSON ↔ Python roundtrip that happens with every API call.

    This is purely educational — no file I/O here, just string conversions.
    """
    print()
    print("─" * 50)
    print("  JSON ↔ PYTHON ROUNDTRIP DEMO")
    print("─" * 50)

    # Step 1: Imagine this is raw text your app received from an API
    api_response_text = '{"status": "ok", "user": "Alice", "score": 42, "active": true}'

    print(f"\n[1] Raw JSON text (what an API sends over the network):")
    print(f"    {api_response_text}")
    print(f"    Type: {type(api_response_text)}")   # → <class 'str'>

    # Step 2: json.loads() parses the string into a Python dict
    python_dict = json.loads(api_response_text)

    print(f"\n[2] After json.loads() — now a real Python dict:")
    print(f"    {python_dict}")
    print(f"    Type: {type(python_dict)}")          # → <class 'dict'>
    print(f"    Access values: python_dict['user'] = {python_dict['user']!r}")

    # Step 3: Modify it in Python, then send it back as JSON
    python_dict["score"] += 10
    python_dict["last_seen"] = "2026-02-14"

    updated_json = json.dumps(python_dict, indent=4)

    print(f"\n[3] After modifying + json.dumps() — ready to send back to API:")
    print(updated_json)
    print("─" * 50)
    print()


# =============================================================================
# MAIN MENU — ties everything together
# =============================================================================

def main():
    print()
    print("╔══════════════════════════════════╗")
    print("║       APP CONFIG MANAGER         ║")
    print("║   (powered by Python + JSON)     ║")
    print("╚══════════════════════════════════╝")

    while True:
        print("\nWhat would you like to do?")
        print("  1. Show current settings")
        print("  2. Update a setting")
        print("  3. Update a notification preference")
        print("  4. Update a folder path")
        print("  5. Reset to defaults")
        print("  6. See JSON ↔ Python demo")
        print("  7. Exit")

        choice = input("\nEnter choice (1-7): ").strip()

        if choice == "1":
            show_settings()

        elif choice == "2":
            settings = load_config()
            # Only show top-level settings that are not nested dicts
            simple_keys = [k for k, v in settings.items() if not isinstance(v, dict) and not isinstance(v, list)]
            print(f"\nSimple settings you can update: {simple_keys}")
            key = input("Setting name: ").strip()
            value = input("New value: ").strip()

            # Try to convert the input to the right Python type.
            # APIs often need you to send the correct type, not just a string.
            if value.lower() == "true":
                value = True
            elif value.lower() == "false":
                value = False
            elif value.isdigit():
                value = int(value)

            update_setting(key, value)

        elif choice == "3":
            settings = load_config()
            notif_keys = list(settings["notifications"].keys())
            print(f"\nNotification settings: {notif_keys}")
            key = input("Which notification to toggle (key name): ").strip()
            value = input("Value (true/false): ").strip().lower()
            update_nested_setting("notifications", key, value == "true")

        elif choice == "4":
            settings = load_config()
            folder_keys = list(settings["folder_paths"].keys())
            print(f"\nFolder settings: {folder_keys}")
            key = input("Which folder to update: ").strip()
            value = input("New path: ").strip()
            update_nested_setting("folder_paths", key, value)

        elif choice == "5":
            confirm = input("Reset ALL settings to defaults? (yes/no): ").strip().lower()
            if confirm == "yes":
                reset_to_defaults()
            else:
                print("Reset cancelled.")

        elif choice == "6":
            show_api_example()

        elif choice == "7":
            print("\nGoodbye!")
            break

        else:
            print("Invalid choice — enter a number between 1 and 7.")


if __name__ == "__main__":
    main()
