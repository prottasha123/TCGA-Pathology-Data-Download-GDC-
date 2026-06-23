import requests
import os
import time

DATA_ENDPOINT = "https://api.gdc.cancer.gov/data/"

base_folder = "reports"

if not os.path.exists("failed_files.txt"):
    print("No failed files found.")
    exit()

with open("failed_files.txt") as f:
    failed_ids = [line.strip() for line in f]

print("Retrying failed downloads:", len(failed_ids))

success = 0
failed = 0

for i, file_id in enumerate(failed_ids, start=1):

    url = DATA_ENDPOINT + file_id
    file_path = os.path.join(base_folder, file_id + ".pdf")

    try:

        r = requests.get(url, stream=True, timeout=300)

        if r.status_code == 200:

            with open(file_path, "wb") as f:

                for chunk in r.iter_content(8192):

                    if chunk:
                        f.write(chunk)

            print(f"Recovered -> {i} / {len(failed_ids)}")

            success += 1

        else:

            print("Still failing:", file_id)
            failed += 1

    except Exception as e:

        print("Error:", file_id)
        failed += 1

    time.sleep(1)

print("\nRetry Summary")
print("Recovered:", success)
print("Still Failed:", failed)


# python retry_failed_downloads.py

