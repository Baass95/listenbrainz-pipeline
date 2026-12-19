import json
from pathlib import Path
from datetime import datetime, timezone
folder = Path("data/raw")

file_json = list(folder.rglob("*.json"))
files = file_json[0:None]
listens = []
for file in files:
    with open (file,"r",encoding ="utf-8") as f:
        data = json.load(f)


    for element in data["payload"]["listens"]:
        # Some keys MUST exist in the data, so we use [] (Script will fail if any is missing). Some can be optional, hence why we use .get() for those
        row = {"listened_at": datetime.fromtimestamp(element["listened_at"],tz=timezone.utc), # To Datetime using UTC time and not the default local time
                "recording_msid": element["recording_msid"],
                "track_name": element["track_metadata"]["track_name"],
                "artist_name" : element["track_metadata"]["artist_name"],
                "release_name": element["track_metadata"].get("release_name"),
                # default to {} so a missing mbid_mapping won't break the second .get() call
                "release_mbid" : element["track_metadata"].get("mbid_mapping",{}).get("release_mbid"), 
                "recording_mbid" : element["track_metadata"].get("mbid_mapping",{}).get("recording_mbid"),
                "user_name" : element["user_name"]
                }
        listens.append(row)
print(len(listens))

print(listens[0])
listens_filtered = []
seen_keys = set()
for element in listens:
    # We use listened_at time, the user name and the recording messy id to create a key in order to remove duplicates
    # e.g if we download multiple times the same data
    new_key = (element["listened_at"],element["user_name"],element["recording_msid"])
    if new_key not in seen_keys:
        seen_keys.add(new_key)
        listens_filtered.append(element)
        
print(len(listens)-len(listens_filtered))
