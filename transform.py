import json
from pathlib import Path

folder = Path("data/raw")

file_json = list(folder.rglob("*.json"))
files = file_json[0:None]
track_list = []
for file in files:
    with open (file,"r",encoding ="utf-8") as f:
        data = json.load(f)


    for element in data["payload"]["listens"]:
        row = {"listened_at": element["listened_at"],
                "recording_msid": element["recording_msid"],
                "track_name": element["track_metadata"]["track_name"],
                "artist_name" : element["track_metadata"]["artist_name"],
                "release_name": element["track_metadata"].get("release_name"),
                "release_mbid" : element["track_metadata"].get("mbid_mapping",{}).get("release_mbid"),
                "recording_mbid" : element["track_metadata"].get("mbid_mapping",{}).get("recording_mbid"),
                "user_name" : element["user_name"]
                }
        track_list.append(row)
print(len(track_list))