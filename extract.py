import os
import requests
import json
import time


API_URL = "https://api.listenbrainz.org"
USER_NAME = "luv7bangtann"
OUTPUT_FOLDER = os.path.join("data","raw")

def run():
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)
    URL_LISTENS = f"{API_URL}/1/user/{USER_NAME}/listens"
    print(URL_LISTENS)
    last_listened = 0 
    page_count = 0 
    total_listens = 0
    while True:
        param = {
            "count": 100,
            "max_ts": last_listened
        }
        if last_listened == 0:
            param = {
                "count": 100

            }

        i = 0
        timeout_list = [5,10]
        while i <=2:
            try: 
                response = requests.get(URL_LISTENS, timeout = 5, params = param)
                
            except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as e:
                print(f"Request failed, Attempt {i+1}/3")
                if i == 2:
                    raise RuntimeError(f"Extraction failed at page {page_count+1}") from e     
                time.sleep(timeout_list[i])
                i += 1  
    
            else:
                break
        response.raise_for_status()
        data = response.json()
        if data["payload"]["count"] == 0:
            break
        last_listened = data["payload"]["listens"][-1]["listened_at"]
        total_listens += data["payload"]["count"]
        page_count += 1
        
        print(f"Page {page_count}")
        # Save page
        run_ts = int(time.time())
        file_path = os.path.join(OUTPUT_FOLDER,f"Page_{page_count}_{USER_NAME}_{run_ts}.json")
        with open(file_path,"x", encoding ="utf-8") as f:
            json.dump(data, f, ensure_ascii= False, indent=4)
        time.sleep(0.1)
    print(f"Total pages: {page_count}")
    print(f"Total listens: {total_listens}")

if __name__ == "__main__":
    run()