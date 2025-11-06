import spacy
from geopy.geocoders import Nominatim
import folium

# Load a pre-trained spaCy model (you might need to download it: python -m spacy download en_core_web_sm)
nlp = spacy.load("en_core_web_sm")

# Sample news article text
news_article = """
Breaking News: A major earthquake has struck San Francisco, California.
Reports are coming in of damage in Los Angeles and Sacramento.
The governor has declared a state of emergency.
Further tremors were felt as far away as Reno, Nevada.
"""

def geolocate_news(text):
    """
    Extracts place names from news text and geolocates them.

    Args:
        text (str): The news article text.

    Returns:
        list: A list of tuples, where each tuple contains the place name and its coordinates (latitude, longitude).
    """
    doc = nlp(text)
    locations = []
    geolocator = Nominatim(user_agent="geolocate_news")  # Important: Specify a user agent

    for ent in doc.ents:
        if ent.label_ == "GPE":  # GPE = Geopolitical Entity (city, country, etc.)
            try:
                location = geolocator.geocode(ent.text)
                if location:
                    locations.append((ent.text, (location.latitude, location.longitude)))
            except Exception as e:
                print(f"Error geocoding {ent.text}: {e}")
    return locations

def create_map(locations):
    """
    Creates an interactive map with markers for each location.

    Args:
        locations (list): A list of tuples, where each tuple contains the place name and its coordinates.

    Returns:
        folium.Map: A Folium map object.
    """
    if not locations:
        print("No locations found to map.")
        return None

    # Calculate the average latitude and longitude for the map's center
    latitudes = [loc[1][0] for loc in locations]
    longitudes = [loc[1][1] for loc in locations]
    center_lat = sum(latitudes) / len(latitudes)
    center_lon = sum(longitudes) / len(longitudes)

    m = folium.Map(location=[center_lat, center_lon], zoom_start=6)

    for place, coords in locations:
        folium.Marker(
            location=coords,
            popup=place,
            icon=folium.Icon(color="red"),
        ).add_to(m)

    return m

if __name__ == "__main__":
    # Example usage:
    extracted_locations = geolocate_news(news_article)

    if extracted_locations:
        print("Extracted Locations:")
        for place, coords in extracted_locations:
            print(f"{place}: {coords}")

        news_map = create_map(extracted_locations)
        if news_map:
            news_map.save("news_map.html")  # Save the map to an HTML file
            print("Map saved to news_map.html")
    else:
        print("No locations were extracted from the news article.")