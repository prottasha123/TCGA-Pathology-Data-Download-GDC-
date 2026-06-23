import os

base_folder = "Pathology Data"

total_files = 0
total_size = 0

print("\nCancer Type Report Counts\n")
print("-" * 40)

for folder in sorted(os.listdir(base_folder)):

    folder_path = os.path.join(base_folder, folder)

    if os.path.isdir(folder_path):

        files = os.listdir(folder_path)
        file_count = len(files)

        size = 0
        for f in files:
            size += os.path.getsize(os.path.join(folder_path, f))

        size_mb = size / (1024*1024)

        print(f"{folder}  →  {file_count} reports  →  {size_mb:.2f} MB")

        total_files += file_count
        total_size += size

print("\n-----------------------------------")

print("Total Reports:", total_files)
print("Total Size:", round(total_size/(1024*1024*1024),2), "GB")



# python show_all_data.py

# tree reports

# Get-ChildItem -Recurse -File | Measure-Object

# Get-ChildItem -Recurse | Measure-Object -Property Length -Sum




