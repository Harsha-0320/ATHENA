"""Public city weather via Open-Meteo. No model, account or transcript is sent."""
import json
import re
from urllib.parse import urlencode
from urllib.request import urlopen

ASK = "Which city should I check? Say “weather in Pune” or type your city below."
GEOCODE = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST = "https://api.open-meteo.com/v1/forecast"


def fetch(url, **params):
    with urlopen(url+"?"+urlencode(params),timeout=5) as response:
        return json.loads(response.read(200000))


def city_for(message):
    text = " ".join(message.split()).strip(" .!?,")
    if not re.search(r"\b(weather|weather forecast|temperature|is it raining|will it rain)\b", text, re.I):
        return None
    if re.fullmatch(r"what is (?:the )?(?:weather|temperature)", text, re.I) and "the " not in text.lower():
        return None
    if re.search(r"\b(temperature of|temperature in (?:celsius|fahrenheit|kelvin)|machine learning|weather api|theory|algorithm|forecasting|python|java|financial|sales)\b",text,re.I):
        return None
    if re.search(r"\b(explain|define|meaning|difference|how does|body|cpu|model|code|yesterday|historical|climate|weathering)\b",text,re.I):
        return None
    match = re.search(r"\b(?:in|for|at|of)\s+(.+)$",text,re.I)
    if not match:
        match = re.fullmatch(r"weather\s+(.+)",text,re.I)
    city = match[1] if match else ""
    city = re.sub(r"^(?:today|tomorrow) (?:in |for )?", "", city, flags=re.I)
    city = re.sub(r"\b(today|tomorrow|right now|now|please|this evening|tonight)\b.*$", "",city,flags=re.I).strip(" ,")
    if not city:
        prefix = re.fullmatch(r"(?:today'?s )?([A-Za-z -]{2,45}) weather(?: today| tomorrow)?",text)
        if prefix and not re.search(r"\b(what|the|current|tell|how|local|show|check|is|my|your|get)\b",prefix[1],re.I):
            city = prefix[1]
    if not re.fullmatch(r"[^\W\d_][^\W\d_ '’-]*(?:[ '’-][^\W\d_]+){0,3}",city) or city.lower() in ("my city","my location","here","me","my area","near me","please","report","forecast","right now"):
        return ""
    return city


def conditions(code):
    if code == 0:
        return "clear skies"
    if code in (1,2,3):
        return ("mainly clear skies","partly cloudy skies","overcast skies")[code-1]
    if code in (45,48):
        return "fog"
    if 51 <= code <= 57:
        return "drizzle"
    if 61 <= code <= 67 or 80 <= code <= 82:
        return "rain"
    if 71 <= code <= 77 or code in (85,86):
        return "snow"
    if code in (95,96,99):
        return "thunderstorms"
    return "variable conditions"


def answer(message):
    city = city_for(message)
    if city is None:
        return None
    def response(reply, **extra):
        return dict(mode="weather",source="Live weather · Open-Meteo",reply=reply,**extra)
    if not city:
        return response(ASK,needs_city=True)
    try:
        places = fetch(GEOCODE,name=city,count=1,language="en").get("results")
        if not places:
            return response("I couldn't find that city. Check the spelling or try a nearby city.",needs_city=True)
        place = places[0]
        location = ", ".join(dict.fromkeys(x for x in [place["name"],place.get("admin1"),place.get("country")] if x))
        data = fetch(FORECAST,latitude=place["latitude"],longitude=place["longitude"],
                     current="temperature_2m,weather_code",timezone="auto",forecast_days=2,
                     daily="temperature_2m_max,temperature_2m_min,precipitation_probability_max,weather_code")
        current, daily = data["current"], data["daily"]
        i = int(bool(re.search(r"\btomorrow\b",message,re.I)))
        opening = (f"Tomorrow in {location}, expect {conditions(daily['weather_code'][i])}." if i else
                   f"In {location}, it's {current['temperature_2m']:.0f}°C with {conditions(current['weather_code'])} as of {current['time'][-5:]} local time.")
        reply = opening + (f" The forecast for {daily['time'][i]} is a low of {daily['temperature_2m_min'][i]:.0f}°C "
                           f"and a high of {daily['temperature_2m_max'][i]:.0f}°C.")
        chance = daily["precipitation_probability_max"][i]
        if chance is not None:
            reply += f" Peak precipitation probability is {chance}%."
        return response(reply)
    except (OSError,ValueError,KeyError,IndexError,TypeError):
        return response("I couldn't retrieve live weather. Please check the connection and try again.",needs_city=True)
