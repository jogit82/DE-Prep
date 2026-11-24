# Day 2: Lists & Dictionaries (Mapping & Filtering Data)
# Create a list of 5 Norwegian city dictionaries containing "name", "pop", and "county". Write three list comprehensions to:
# 	1. Extract a list of all city names in lowercase (.lower()).
# 	2. Filter only cities with a population over 100,000.
cities = [
    {"pop": 709000, "county": "East"},
    {"name": "Bergen", "pop": 280000, "county": "West"},
    {"name": "Trondheim", "pop": 190000, "county": "Central"},
    {"name": "Stavanger", "pop": 130000, "county": "Southwest"},
    {"name": "Tromsø", "pop": 75000, "county": "North"},
]

# Lists: .append, .extend, .insert, .remove, .pop, .clear, index, .count, .sort, .reverse, .copy, len(), min(), max(), sum(), any(), all()
dense_cities = [
    {
        "name": c.get("name", "Unknown name").lower(),
        "county": c.get("county", "Unknown county"),
    }
    for c in cities
    if c.get("pop", 0) > 100000
]

print(dense_cities)

# list comprehensions are a concise way to create lists in Python. In the first snippet, we filter and transform a list of items based on a condition, while in the second snippet, we calculate prices with tax using both list comprehensions and the `map` function. Both approaches achieve similar results but differ in syntax and readability.
prices = [10, 20, 30]
with_tax = [p * 1.25 for p in prices]
print(with_tax)

with_tax2 = list(map(lambda p: p * 1.25, prices))
print(with_tax)
