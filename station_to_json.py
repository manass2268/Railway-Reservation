import json

# Create list of dictionaries for real JSON format
stations_json = []
for entry in station_entries:
    railway_zone, station_code, station_name, division, state = entry
    station_dict = {
        "Railway": railway_zone,
        "Station Code": station_code,
        "Station Name": station_name,
        "Division": division,
        "State": state
    }
    stations_json.append(station_dict)

# Save as proper JSON
json_output_path = "/mnt/data/cleaned_stations.json"
with open(json_output_path, "w", encoding="utf-8") as json_file:
    json.dump(stations_json, json_file, indent=4)

json_output_path
