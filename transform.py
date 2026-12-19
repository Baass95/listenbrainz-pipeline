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
        row = {"listened_at": datetime.fromtimestamp(element["listened_at"],tz=timezone.utc),
                "recording_msid": element["recording_msid"],
                "track_name": element["track_metadata"]["track_name"],
                "artist_name" : element["track_metadata"]["artist_name"],
                "release_name": element["track_metadata"].get("release_name"),
                "release_mbid" : element["track_metadata"].get("mbid_mapping",{}).get("release_mbid"),
                "recording_mbid" : element["track_metadata"].get("mbid_mapping",{}).get("recording_mbid"),
                "user_name" : element["user_name"]
                }
        listens.append(row)
print(len(listens))

print(listens[0])
listens_filtered = []
seen_key = set()
for element in listens:
    new_key = (element["listened_at"],element["user_name"],element["recording_msid"])
    if new_key not in seen_key:
        seen_key.add(new_key)
        listens_filtered.append(element)
        
print(len(listens)-len(listens_filtered))
