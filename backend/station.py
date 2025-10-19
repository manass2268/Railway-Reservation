import json
import re

stations = []

with open("sat.txt", "r", encoding="utf-8") as f:
    lines = f.readlines()

for line in lines:
    # Find all station-code pairs using regex (station name followed by code)
    matches = re.findall(r'([A-Z][A-Za-z .\-]+)\s+([A-Z]{2,5})', line)
    for match in matches:
        station_name = match[0].strip()
        station_code = match[1].strip()
        stations.append({
            "station_name": station_name,
            "station_code": station_code
        })

with open("satpdf.json", "w", encoding="utf-8") as f:
    json.dump(stations, f, ensure_ascii=False, indent=2)

print(f"Extracted {len(stations)} stations to satpdf.json")