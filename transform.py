import json
from pathlib import Path
from datetime import datetime, timezone
import pyarrow as pa
import pyarrow.parquet as pq

def run():

    folder = Path("data/raw")
    file_json = list(folder.rglob("*.json"))
    listens = []
    for file in file_json:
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

    listens_filtered = []
    seen_keys = set()
    for element in listens:
        # We use listened_at time, the user name and the recording messy id to create a key in order to remove duplicates
        # e.g if we download multiple times the same data
        new_key = (element["listened_at"],element["user_name"],element["recording_msid"])
        if new_key not in seen_keys:
            seen_keys.add(new_key)
            listens_filtered.append(element)
            
    print(f"Duplicates removed : {len(listens)-len(listens_filtered)}")

    # Profiling
    keys = listens_filtered[0].keys()
    keys_none = dict.fromkeys(keys,0)
    n_rows = len(listens_filtered)
    for element in listens_filtered:
        for key in keys:
            if element[key] is None:
                keys_none[key] +=1

    print(f"Total number of listens {n_rows}")
    for key in keys_none:
        print(f"{key} | None : {keys_none[key]} | Ratio : {100*keys_none[key]/n_rows:.2f} %")

    listens_table = pa.Table.from_pylist(listens_filtered)

    folder_clean = Path("data","clean")
    folder_clean.mkdir(parents=True, exist_ok=True)
    clean_file = folder_clean / "listens.parquet"
    pq.write_table(listens_table,clean_file)

    print(f"Saved to :{clean_file}")
    print(f"Rows written : {listens_table.num_rows}")

if __name__ == "__main__":
    run()