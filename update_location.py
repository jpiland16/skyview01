import msgspec
from location import get_location

location = get_location()

with open("location.json", "wb") as file:
    file.write(msgspec.json.encode(location))
