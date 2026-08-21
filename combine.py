import pandas as pd
import glob
import os

folder = "nse_data"

files = glob.glob(os.path.join(folder, "*.csv"))

print(f"Found {len(files)} CSV files")

if not files:
    print("No CSV files found.")
    exit()

dataframes = []

for file in files:
    print(f"Reading: {file}")
    df = pd.read_csv(file)
    dataframes.append(df)

combined = pd.concat(dataframes, ignore_index=True)

output_file = os.path.join(folder, "combined.csv")
combined.to_csv(output_file, index=False)

print(f"\nDone!")
print(f"Combined {len(files)} files")
print(f"Total rows: {len(combined)}")
print(f"Saved to: {output_file}")