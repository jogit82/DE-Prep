import csv

cities = [
    {"city": "Oslo", "county": "Oslo"},
    {"county": "Vestland"},
    {"city": "Trondheim", "county": "Sør-Trøndelag"},
    {"city": "Stavanger"},
]


# helper function for complex logic and cleaner
def clean_city(row):
    city = row.get("city", "Unknown city")
    if city.lower() == "oslo":
        return "Oslo(Current capital city)"
    if city.lower() == "trondheim":
        return "Trondheim(Former capital city)"
    return city


with open("norway_cities.csv", "w", newline="", encoding="utf-8") as csvfile:
    fieldnames = ["city", "county"]
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

    writer.writeheader()
    for row in cities:
        writer.writerow(
            {
                "city": clean_city(row),
                "county": row.get("county", "Unknown county"),
            }
        )
