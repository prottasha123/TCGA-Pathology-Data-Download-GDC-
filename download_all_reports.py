import requests
import os
import time
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

FILES_ENDPOINT = "https://api.gdc.cancer.gov/files"
DATA_ENDPOINT = "https://api.gdc.cancer.gov/data/"

MAX_THREADS = 6
RETRIES = 10

failed_files = []

# -----------------------------
# Create session with retry
# -----------------------------
def create_session():

    session = requests.Session()

    retry_strategy = Retry(
        total=RETRIES,
        backoff_factor=1,
        status_forcelist=[429,500,502,503,504],
        allowed_methods=["GET"]
    )

    adapter = HTTPAdapter(max_retries=retry_strategy)

    session.mount("https://",adapter)
    session.mount("http://",adapter)

    return session

session = create_session()

# -----------------------------
# API filter
# -----------------------------
filters = {
    "op":"in",
    "content":{
        "field":"files.data_type",
        "value":["Pathology Report"]
    }
}

params = {
    "filters":filters,
    "fields":"file_id,file_name,file_size,cases.project.project_id",
    "format":"JSON",
    "size":"12000"
}

# -----------------------------
# STEP 1: Collect metadata
# -----------------------------
print("Collecting pathology report metadata...")

response = session.post(FILES_ENDPOINT,json=params,timeout=60)
data = response.json()

reports = data["data"]["hits"]
total_reports = len(reports)

print("Total reports:",total_reports)

# -----------------------------
# Folder setup
# -----------------------------
base_folder = "Pathology Data"
os.makedirs(base_folder,exist_ok=True)

# -----------------------------
# Ordered printing system
# -----------------------------
results = {}
next_to_print = 1
lock = threading.Lock()

success = 0
failed = 0

# -----------------------------
# Download function
# -----------------------------
def download_report(index,report):

    file_id = report["file_id"]
    project = report["cases"][0]["project"]["project_id"]
    size_mb = report["file_size"]/(1024*1024)

    folder = os.path.join(base_folder,project)
    os.makedirs(folder,exist_ok=True)

    file_path = os.path.join(folder,file_id + ".pdf")

    if os.path.exists(file_path):
        return (index,project,size_mb,True,file_id)

    url = DATA_ENDPOINT + file_id

    for attempt in range(RETRIES):

        try:

            time.sleep(0.2)

            r = session.get(url,stream=True,timeout=300)

            if r.status_code == 200:

                with open(file_path,"wb") as f:
                    for chunk in r.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)

                return (index,project,size_mb,True,file_id)

        except Exception as e:

            wait = 2**attempt
            print(f"Retry {attempt+1} | File {index} | waiting {wait}s | {e}")
            time.sleep(wait)

    return (index,project,size_mb,False,file_id)

# -----------------------------
# STEP 4: Parallel download
# -----------------------------
print("\nStarting parallel download...\n")

with ThreadPoolExecutor(max_workers=MAX_THREADS) as executor:

    futures = {
        executor.submit(download_report,i,r):i
        for i,r in enumerate(reports,start=1)
    }

    for future in as_completed(futures):

        index,project,size_mb,ok,file_id = future.result()

        with lock:

            results[index] = (project,size_mb,ok,file_id)
           
            while next_to_print in results:

                p,s,ok,fid = results[next_to_print]

                if ok:
                    print(f"Downloaded -> {next_to_print} / {total_reports} | {p} | {s:.2f} MB")
                    success += 1
                else:
                    print(f"FAILED -> {next_to_print} | {p} | {fid}")
                    failed_files.append(fid)
                    failed += 1

                next_to_print += 1

# -----------------------------
# Save failed IDs
# -----------------------------
if failed_files:

    with open("failed_files.txt","w") as f:
        for fid in failed_files:
            f.write(fid+"\n")

    print("\nFailed file list saved to failed_files.txt")

# -----------------------------
# Summary
# -----------------------------
print("\nDownload Summary")
print("Successful:",success)
print("Failed:",failed)
print("Total:",total_reports)



# python download_all_reports.py

