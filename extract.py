import os
import requests
import json
import time

API_URL = "https://api.listenbrainz.org"
USER_NAME = "luv7bangtann"
OUTPUT_FOLDER = os.path.join("data","raw")
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

URL_LISTENS = f"{API_URL}/1/user/{USER_NAME}/listens"

print(URL_LISTENS)
param = {
    "count": 100,}
response = requests.get(URL_LISTENS, timeout = 5, params = param)
response.raise_for_status()
data = response.json()
print(data["payload"]["count"])
print(len(data["payload"]["listens"]))

run_ts = int(time.time())
file_path = os.path.join(OUTPUT_FOLDER,f"{USER_NAME}_{run_ts}.json")

with open(file_path, "x", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=4)




