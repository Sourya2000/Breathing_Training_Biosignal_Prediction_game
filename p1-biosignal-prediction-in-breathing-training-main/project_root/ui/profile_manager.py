import json
import os
from config import PROFILE_PATH

# JSON or SQLLite ?
def load_profiles():
    if not os.path.exists(PROFILE_PATH):
        return []
    with open(PROFILE_PATH, 'r') as f:
        return json.load(f)

def save_profiles(profiles):
    with open(PROFILE_PATH, 'w') as f:
        json.dump(profiles, f, indent=4)

def get_latest_profile():
    profiles = load_profiles()
    return profiles[-1] if profiles else None
