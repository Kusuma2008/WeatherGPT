# ============================================================
# main.py
# WeatherGPT Backend
# ============================================================

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from weather import (
    geocode_city,
    get_weather
)

from climate import (
    climate_summary,
    rainfall_for_year,
    average_annual_rainfall,
    highest_rainfall_year,
    lowest_rainfall_year,
    rainfall_trend,
    yearly_rainfall,
    monthly_rainfall,
    compare_years,
    get_subdivision,
    available_years
)

from query_engine import (
    understand_question
)


# ============================================================
# CREATE FASTAPI APP
# ============================================================

app = FastAPI(
    title="WeatherGPT API",
    description=(
        "AI-powered conversational weather "
        "and climate information platform"
    ),
    version="1.0"
)


# ============================================================
# CORS
# ============================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# ============================================================
# REQUEST MODELS
# ============================================================

class WeatherRequest(BaseModel):
    city: str


class ChatRequest(BaseModel):
    city: str
    question: str
    language: str = "en"


# ============================================================
# CITY ALIASES
# ============================================================

CITY_ALIASES = {

    "madras": "Chennai",

    "bombay": "Mumbai",

    "bangalore": "Bengaluru",

    "bengaluru": "Bengaluru",

    "calcutta": "Kolkata",

    "cochin": "Kochi",

    "trivandrum": "Thiruvananthapuram",

    "mysore": "Mysuru",

    "mangalore": "Mangalore",

    "mangaluru": "Mangalore",

    "vizag": "Visakhapatnam"

}


# ============================================================
# CANONICAL CITY
# ============================================================

def get_canonical_city(city):

    if not city:
        return city

    clean_city = str(city).strip()

    lower_city = clean_city.lower()

    if lower_city in CITY_ALIASES:
        return CITY_ALIASES[lower_city]

    return clean_city.title()


# ============================================================
# WEATHER DESCRIPTION
# ============================================================

def describe_weather(code):

    if code is None:
        return "Weather information unavailable"

    if code == 0:
        return "Clear sky ☀️"

    elif code in [1, 2, 3]:
        return "Partly cloudy ⛅"

    elif code in [45, 48]:
        return "Foggy 🌫️"

    elif code in [51, 53, 55]:
        return "Drizzle 🌦️"

    elif code in [61, 63, 65]:
        return "Rainy 🌧️"

    elif code in [66, 67]:
        return "Freezing rain 🌧️"

    elif code in [71, 73, 75, 77]:
        return "Snowy ❄️"

    elif code in [80, 81, 82]:
        return "Rain showers 🌦️"

    elif code in [85, 86]:
        return "Snow showers ❄️"

    elif code in [95, 96, 99]:
        return "Thunderstorm ⛈️"

    return "Variable weather"


# ============================================================
# ADVISORY GENERATOR
# ============================================================

def generate_advisory(
    temperature,
    wind_speed,
    precipitation,
    rain_probability,
    weather_code
):

    advisories = []

    if (
        isinstance(precipitation, (int, float))
        and precipitation >= 10
    ):

        advisories.append(
            "🌧️ Heavy rainfall is possible. "
            "Carry an umbrella and avoid "
            "waterlogged areas."
        )

    elif (
        isinstance(rain_probability, (int, float))
        and rain_probability >= 60
    ):

        advisories.append(
            "🌦️ There is a high chance of rain. "
            "Consider carrying an umbrella."
        )

    if (
        isinstance(wind_speed, (int, float))
        and wind_speed >= 40
    ):

        advisories.append(
            "💨 Strong winds are possible. "
            "Be cautious near trees and "
            "unsecured objects."
        )

    if (
        isinstance(temperature, (int, float))
        and temperature >= 38
    ):

        advisories.append(
            "🌡️ High temperatures are expected. "
            "Stay hydrated and avoid prolonged "
            "exposure to heat."
        )

    if weather_code in [95, 96, 99]:

        advisories.append(
            "⛈️ Thunderstorm conditions are possible. "
            "Avoid exposed outdoor areas during "
            "lightning."
        )

    if not advisories:

        advisories.append(
            "✅ No special weather advisory "
            "is currently required."
        )

    return advisories


# ============================================================
# HOME
# ============================================================

@app.get("/")
async def root():

    return {
        "message": "WeatherGPT API is running"
    }


# ============================================================
# HEALTH
# ============================================================

@app.get("/health")
async def health():

    return {
        "status": "healthy"
    }


# ============================================================
# WEATHER ENDPOINT
# ============================================================

@app.post("/weather")
async def weather(request: WeatherRequest):

    try:

        city_name = get_canonical_city(
            request.city
        )

        location = await geocode_city(
            city_name
        )

        if not location:

            raise HTTPException(
                status_code=404,
                detail=(
                    f"Location not found: "
                    f"{city_name}"
                )
            )

        weather_data = await get_weather(
            location["latitude"],
            location["longitude"]
        )

        return {
            "location": location,
            "weather": weather_data
        }

    except HTTPException:
        raise

    except Exception as e:

        print(
            "WEATHER ERROR:",
            e
        )

        raise HTTPException(
            status_code=500,
            detail=(
                f"Weather retrieval failed: "
                f"{str(e)}"
            )
        )


# ============================================================
# COMPLETE CLIMATE DASHBOARD
# ============================================================

@app.get("/climate/{city}")
async def climate(city: str):

    try:

        city_name = get_canonical_city(city)

        print(
            "CLIMATE REQUEST:",
            city_name
        )

        subdivision = get_subdivision(
            city_name
        )

        if not subdivision:

            raise HTTPException(
                status_code=404,
                detail=(
                    f"Historical rainfall data "
                    f"is not available for "
                    f"{city_name}"
                )
            )

        result = climate_summary(
            city_name
        )

        if not result:

            raise HTTPException(
                status_code=404,
                detail=(
                    f"No historical climate "
                    f"data found for "
                    f"{city_name}"
                )
            )

        return result

    except HTTPException:
        raise

    except Exception as e:

        print(
            "CLIMATE ERROR:",
            e
        )

        raise HTTPException(
            status_code=500,
            detail=(
                f"Climate analysis failed: "
                f"{str(e)}"
            )
        )


# ============================================================
# AVAILABLE YEARS
# ============================================================

@app.get("/climate/{city}/years")
async def climate_years(city: str):

    try:

        city_name = get_canonical_city(city)

        result = available_years(
            city_name
        )

        if not result:

            raise HTTPException(
                status_code=404,
                detail=(
                    f"No historical rainfall "
                    f"years available for "
                    f"{city_name}"
                )
            )

        return result

    except HTTPException:
        raise

    except Exception as e:

        print(
            "YEARS ERROR:",
            e
        )

        raise HTTPException(
            status_code=500,
            detail=(
                f"Could not retrieve "
                f"available years: {str(e)}"
            )
        )


# ============================================================
# YEARLY RAINFALL API
# ============================================================

@app.get("/climate/{city}/year/{year}")
async def climate_year(
    city: str,
    year: int
):

    try:

        city_name = get_canonical_city(city)

        result = rainfall_for_year(
            city_name,
            year
        )

        if not result:

            raise HTTPException(
                status_code=404,
                detail=(
                    f"No rainfall data available "
                    f"for {city_name} in {year}"
                )
            )

        return result

    except HTTPException:
        raise

    except Exception as e:

        print(
            "YEARLY CLIMATE ERROR:",
            e
        )

        raise HTTPException(
            status_code=500,
            detail=(
                f"Yearly rainfall analysis "
                f"failed: {str(e)}"
            )
        )


# ============================================================
# ALL YEARLY RAINFALL DATA
# ============================================================

@app.get("/climate/{city}/yearly")
async def climate_yearly(city: str):

    try:

        city_name = get_canonical_city(city)

        result = yearly_rainfall(
            city_name
        )

        if not result:

            raise HTTPException(
                status_code=404,
                detail=(
                    f"No yearly rainfall data "
                    f"available for {city_name}"
                )
            )

        return result

    except HTTPException:
        raise

    except Exception as e:

        print(
            "YEARLY DATA ERROR:",
            e
        )

        raise HTTPException(
            status_code=500,
            detail=(
                f"Yearly rainfall retrieval "
                f"failed: {str(e)}"
            )
        )


# ============================================================
# MONTHLY RAINFALL DATA
# ============================================================

@app.get("/climate/{city}/monthly/{year}")
async def climate_monthly(
    city: str,
    year: int
):

    try:

        city_name = get_canonical_city(city)

        result = monthly_rainfall(
            city_name,
            year
        )

        if not result:

            raise HTTPException(
                status_code=404,
                detail=(
                    f"No monthly rainfall data "
                    f"available for "
                    f"{city_name} in {year}"
                )
            )

        return result

    except HTTPException:
        raise

    except Exception as e:

        print(
            "MONTHLY DATA ERROR:",
            e
        )

        raise HTTPException(
            status_code=500,
            detail=(
                f"Monthly rainfall retrieval "
                f"failed: {str(e)}"
            )
        )


# ============================================================
# AVERAGE ANNUAL RAINFALL
# ============================================================

@app.get("/climate/{city}/average")
async def climate_average(city: str):

    try:

        city_name = get_canonical_city(city)

        result = average_annual_rainfall(
            city_name
        )

        if not result:

            raise HTTPException(
                status_code=404,
                detail=(
                    f"Average rainfall data "
                    f"unavailable for {city_name}"
                )
            )

        return result

    except HTTPException:
        raise

    except Exception as e:

        print(
            "AVERAGE CLIMATE ERROR:",
            e
        )

        raise HTTPException(
            status_code=500,
            detail=(
                f"Average rainfall analysis "
                f"failed: {str(e)}"
            )
        )


# ============================================================
# HIGHEST RAINFALL YEAR
# ============================================================

@app.get("/climate/{city}/highest")
async def climate_highest(city: str):

    try:

        city_name = get_canonical_city(city)

        result = highest_rainfall_year(
            city_name
        )

        if not result:

            raise HTTPException(
                status_code=404,
                detail=(
                    f"Highest rainfall data "
                    f"unavailable for {city_name}"
                )
            )

        return result

    except HTTPException:
        raise

    except Exception as e:

        print(
            "HIGHEST CLIMATE ERROR:",
            e
        )

        raise HTTPException(
            status_code=500,
            detail=(
                f"Highest rainfall analysis "
                f"failed: {str(e)}"
            )
        )


# ============================================================
# LOWEST RAINFALL YEAR
# ============================================================

@app.get("/climate/{city}/lowest")
async def climate_lowest(city: str):

    try:

        city_name = get_canonical_city(city)

        result = lowest_rainfall_year(
            city_name
        )

        if not result:

            raise HTTPException(
                status_code=404,
                detail=(
                    f"Lowest rainfall data "
                    f"unavailable for {city_name}"
                )
            )

        return result

    except HTTPException:
        raise

    except Exception as e:

        print(
            "LOWEST CLIMATE ERROR:",
            e
        )

        raise HTTPException(
            status_code=500,
            detail=(
                f"Lowest rainfall analysis "
                f"failed: {str(e)}"
            )
        )


# ============================================================
# RAINFALL TREND
# ============================================================

@app.get("/climate/{city}/trend")
async def climate_trend(city: str):

    try:

        city_name = get_canonical_city(city)

        result = rainfall_trend(
            city_name
        )

        if not result:

            raise HTTPException(
                status_code=404,
                detail=(
                    f"Rainfall trend data "
                    f"unavailable for {city_name}"
                )
            )

        return result

    except HTTPException:
        raise

    except Exception as e:

        print(
            "TREND CLIMATE ERROR:",
            e
        )

        raise HTTPException(
            status_code=500,
            detail=(
                f"Rainfall trend analysis "
                f"failed: {str(e)}"
            )
        )


# ============================================================
# COMPARE TWO YEARS
# ============================================================

@app.get("/climate/{city}/compare/{year1}/{year2}")
async def climate_compare(
    city: str,
    year1: int,
    year2: int
):

    try:

        city_name = get_canonical_city(city)

        result = compare_years(
            city_name,
            year1,
            year2
        )

        if not result:

            raise HTTPException(
                status_code=404,
                detail=(
                    f"Could not compare rainfall "
                    f"for {city_name} between "
                    f"{year1} and {year2}"
                )
            )

        return result

    except HTTPException:
        raise

    except Exception as e:

        print(
            "COMPARE CLIMATE ERROR:",
            e
        )

        raise HTTPException(
            status_code=500,
            detail=(
                f"Rainfall comparison "
                f"failed: {str(e)}"
            )
        )


# ============================================================
# CHAT ENDPOINT
# ============================================================

@app.post("/chat")
async def chat(request: ChatRequest):

    try:

        question = (
            request.question
            .lower()
            .strip()
        )

        language = request.language

        print("================================")
        print("USER QUESTION:", question)
        print("SELECTED CITY:", request.city)
        print("LANGUAGE:", language)
        print("================================")

        # ====================================================
        # UNDERSTAND QUESTION
        # ====================================================

        analysis = understand_question(
            question
        )

        intent = analysis.get(
            "intent",
            "general"
        )

        time_period = analysis.get(
            "time",
            "current"
        )

        detected_city = analysis.get(
            "city"
        )

        climate_query = analysis.get(
            "climate_query"
        )

        years = analysis.get(
            "years",
            []
        )

        print("INTENT:", intent)
        print("TIME:", time_period)
        print("DETECTED CITY:", detected_city)
        print("CLIMATE QUERY:", climate_query)
        print("YEARS:", years)

        # ====================================================
        # DETERMINE CITY
        # ====================================================

        if detected_city:

            actual_city = get_canonical_city(
                detected_city
            )

        else:

            actual_city = get_canonical_city(
                request.city
            )

        print(
            "ACTUAL CITY:",
            actual_city
        )

        # ====================================================
        # CLIMATE QUESTIONS
        # ====================================================

        if intent == "climate":

            subdivision = get_subdivision(
                actual_city
            )

            if not subdivision:

                raise HTTPException(
                    status_code=404,
                    detail=(
                        "Historical rainfall data "
                        f"is not available for "
                        f"{actual_city}"
                    )
                )

            # ------------------------------------------------
            # SPECIFIC YEAR
            # ------------------------------------------------

            if climate_query == "year":

                if len(years) < 1:

                    answer = (
                        "Please specify a year, "
                        "for example: "
                        "'What was the rainfall "
                        "in Chennai in 2012?'"
                    )

                else:

                    result = rainfall_for_year(
                        actual_city,
                        years[0]
                    )

                    if not result:

                        answer = (
                            f"I couldn't find "
                            f"historical rainfall "
                            f"data for "
                            f"{actual_city} "
                            f"in {years[0]}."
                        )

                    else:

                        answer = (
                            f"🌧️ Historical rainfall "
                            f"for {actual_city} "
                            f"({result['subdivision']}) "
                            f"in {result['year']}:\n\n"
                            f"📊 Annual rainfall: "
                            f"{result['rainfall_mm']:.1f} mm"
                        )

            # ------------------------------------------------
            # COMPARE
            # ------------------------------------------------

            elif climate_query == "compare":

                if len(years) < 2:

                    answer = (
                        "Please provide two years "
                        "to compare."
                    )

                else:

                    result = compare_years(
                        actual_city,
                        years[0],
                        years[1]
                    )

                    if not result:

                        answer = (
                            "I couldn't find "
                            "rainfall data for "
                            "both years."
                        )

                    else:

                        if (
                            result[
                                "percentage_change"
                            ]
                            is not None
                        ):

                            change_text = (
                                f"{result['percentage_change']:.2f}%"
                            )

                        else:

                            change_text = "N/A"

                        answer = (
                            f"📊 Rainfall comparison "
                            f"for {actual_city}:\n\n"

                            f"📅 {result['year1']}: "
                            f"{result['rainfall_year1_mm']:.1f} mm\n"

                            f"📅 {result['year2']}: "
                            f"{result['rainfall_year2_mm']:.1f} mm\n\n"

                            f"Difference: "
                            f"{result['difference_mm']:.1f} mm\n"

                            f"Percentage change: "
                            f"{change_text}"
                        )

            # ------------------------------------------------
            # HIGHEST
            # ------------------------------------------------

            elif climate_query == "highest":

                result = highest_rainfall_year(
                    actual_city
                )

                if not result:

                    answer = (
                        "Historical rainfall "
                        "data is unavailable."
                    )

                else:

                    answer = (
                        f"🌧️ The highest annual "
                        f"rainfall recorded in "
                        f"the dataset for "
                        f"{actual_city} "
                        f"({result['subdivision']}) "
                        f"was in {result['year']}.\n\n"

                        f"Rainfall: "
                        f"{result['rainfall_mm']:.1f} mm"
                    )

            # ------------------------------------------------
            # LOWEST
            # ------------------------------------------------

            elif climate_query == "lowest":

                result = lowest_rainfall_year(
                    actual_city
                )

                if not result:

                    answer = (
                        "Historical rainfall "
                        "data is unavailable."
                    )

                else:

                    answer = (
                        f"🌧️ The lowest annual "
                        f"rainfall recorded in "
                        f"the dataset for "
                        f"{actual_city} "
                        f"({result['subdivision']}) "
                        f"was in {result['year']}.\n\n"

                        f"Rainfall: "
                        f"{result['rainfall_mm']:.1f} mm"
                    )

            # ------------------------------------------------
            # AVERAGE
            # ------------------------------------------------

            elif climate_query == "average":

                result = average_annual_rainfall(
                    actual_city
                )

                if not result:

                    answer = (
                        "Historical rainfall "
                        "data is unavailable."
                    )

                else:

                    answer = (
                        f"📊 The average annual "
                        f"rainfall for "
                        f"{actual_city} "
                        f"({result['subdivision']}) "
                        f"is:\n\n"

                        f"🌧️ "
                        f"{result['average_annual_rainfall_mm']:.2f} mm"
                    )

            # ------------------------------------------------
            # TREND
            # ------------------------------------------------

            elif climate_query == "trend":

                result = rainfall_trend(
                    actual_city
                )

                if not result:

                    answer = (
                        "Historical rainfall "
                        "trend data is unavailable."
                    )

                else:

                    answer = (
                        f"📈 Rainfall trend for "
                        f"{actual_city} "
                        f"({result['subdivision']}):\n\n"

                        f"Trend: "
                        f"{result['trend']}\n"

                        f"Slope: "
                        f"{result['slope_mm_per_year']:.3f} "
                        f"mm/year\n\n"

                        f"Dataset period: "
                        f"{result['start_year']}–"
                        f"{result['end_year']}"
                    )

            # ------------------------------------------------
            # GENERAL CLIMATE
            # ------------------------------------------------

            else:

                result = climate_summary(
                    actual_city
                )

                if not result:

                    answer = (
                        "Historical climate "
                        "data is unavailable."
                    )

                else:

                    answer = (
                        f"📊 Historical climate "
                        f"summary for "
                        f"{actual_city} "
                        f"({result['subdivision']}):\n\n"

                        f"🌧️ Average annual "
                        f"rainfall: "
                        f"{result['average_annual_rainfall_mm']:.2f} mm\n\n"

                        f"⬆️ Highest rainfall: "
                        f"{result['highest_rainfall_year']['year']} "
                        f"— "
                        f"{result['highest_rainfall_year']['rainfall_mm']:.1f} mm\n\n"

                        f"⬇️ Lowest rainfall: "
                        f"{result['lowest_rainfall_year']['year']} "
                        f"— "
                        f"{result['lowest_rainfall_year']['rainfall_mm']:.1f} mm\n\n"

                        f"📈 Trend: "
                        f"{result['trend']['trend']}\n"

                        f"Dataset period: "
                        f"{result['trend']['start_year']}–"
                        f"{result['trend']['end_year']}"
                    )

            # =================================================
            # RETURN CLIMATE RESPONSE
            # =================================================

            return {

                "location": {
                    "name": actual_city
                },

                "answer": answer,

                "intent": "climate",

                "time": time_period,

                "climate_query": climate_query,

                "years": years

            }

        # ====================================================
        # LIVE WEATHER
        # ====================================================

        location = await geocode_city(
            actual_city
        )

        if not location:

            raise HTTPException(
                status_code=404,
                detail=(
                    f"Location not found: "
                    f"{actual_city}"
                )
            )

        weather_data = await get_weather(
            location["latitude"],
            location["longitude"]
        )

        # ====================================================
        # CURRENT WEATHER
        # ====================================================

        current = weather_data.get(
            "current",
            {}
        )

        temperature = current.get(
            "temperature_2m",
            "N/A"
        )

        humidity = current.get(
            "relative_humidity_2m",
            "N/A"
        )

        feels_like = current.get(
            "apparent_temperature",
            "N/A"
        )

        wind_speed = current.get(
            "wind_speed_10m",
            "N/A"
        )

        precipitation = current.get(
            "precipitation",
            "N/A"
        )

        weather_code = current.get(
            "weather_code",
            None
        )

        current_description = describe_weather(
            weather_code
        )

        # ====================================================
        # DAILY FORECAST
        # ====================================================

        daily = weather_data.get(
            "daily",
            {}
        )

        dates = daily.get(
            "time",
            []
        )

        max_temperatures = daily.get(
            "temperature_2m_max",
            []
        )

        min_temperatures = daily.get(
            "temperature_2m_min",
            []
        )

        rain_probabilities = daily.get(
            "precipitation_probability_max",
            []
        )

        rainfall = daily.get(
            "precipitation_sum",
            []
        )

        wind_max = daily.get(
            "wind_speed_10m_max",
            []
        )

        daily_weather_codes = daily.get(
            "weather_code",
            []
        )

        # ====================================================
        # TOMORROW
        # ====================================================

        if len(dates) > 1:

            tomorrow_date = dates[1]

            tomorrow_max = (
                max_temperatures[1]
                if len(max_temperatures) > 1
                else "N/A"
            )

            tomorrow_min = (
                min_temperatures[1]
                if len(min_temperatures) > 1
                else "N/A"
            )

            tomorrow_rain_probability = (
                rain_probabilities[1]
                if len(rain_probabilities) > 1
                else "N/A"
            )

            tomorrow_rainfall = (
                rainfall[1]
                if len(rainfall) > 1
                else "N/A"
            )

            tomorrow_wind = (
                wind_max[1]
                if len(wind_max) > 1
                else "N/A"
            )

            tomorrow_code = (
                daily_weather_codes[1]
                if len(daily_weather_codes) > 1
                else None
            )

            tomorrow_description = describe_weather(
                tomorrow_code
            )

        else:

            tomorrow_date = "N/A"
            tomorrow_max = "N/A"
            tomorrow_min = "N/A"
            tomorrow_rain_probability = "N/A"
            tomorrow_rainfall = "N/A"
            tomorrow_wind = "N/A"
            tomorrow_description = "Unavailable"

        # ====================================================
        # ADVISORIES
        # ====================================================

        today_rain_probability = (

            rain_probabilities[0]

            if len(rain_probabilities) > 0

            else "N/A"

        )

        advisories = generate_advisory(
            temperature,
            wind_speed,
            precipitation,
            today_rain_probability,
            weather_code
        )

        # ====================================================
        # NATURAL LANGUAGE RESPONSE
        # ====================================================

        if (
            intent == "temperature"
            and time_period == "tomorrow"
        ):

            answer = (
                f"🌡️ Tomorrow "
                f"({tomorrow_date}) in "
                f"{location['name']}, the "
                f"temperature is expected "
                f"to range from "
                f"{tomorrow_min}°C to "
                f"{tomorrow_max}°C."
            )

        elif intent == "temperature":

            answer = (
                f"🌡️ The current temperature "
                f"in {location['name']} is "
                f"{temperature}°C. "
                f"It feels like "
                f"{feels_like}°C."
            )

        elif (
            intent == "rain"
            and time_period == "tomorrow"
        ):

            answer = (
                f"🌧️ Tomorrow "
                f"({tomorrow_date}) in "
                f"{location['name']}:\n\n"

                f"Weather: "
                f"{tomorrow_description}\n"

                f"Rain probability: "
                f"{tomorrow_rain_probability}%\n"

                f"Expected rainfall: "
                f"{tomorrow_rainfall} mm\n"

                f"Temperature: "
                f"{tomorrow_min}°C - "
                f"{tomorrow_max}°C\n"

                f"Maximum wind: "
                f"{tomorrow_wind} km/h"
            )

        elif intent == "rain":

            answer = (
                f"🌧️ The current weather "
                f"in {location['name']} is "
                f"{current_description}.\n\n"

                f"Current precipitation: "
                f"{precipitation} mm."
            )

        elif intent == "humidity":

            answer = (
                f"💧 The current humidity "
                f"in {location['name']} is "
                f"{humidity}%."
            )

        elif intent == "wind":

            answer = (
                f"💨 The current wind speed "
                f"in {location['name']} is "
                f"{wind_speed} km/h."
            )

        elif intent == "advisory":

            answer = (
                f"📍 Weather advisory for "
                f"{location['name']}:\n\n"

                f"Current condition: "
                f"{current_description}\n"

                f"Temperature: "
                f"{temperature}°C\n"

                f"Humidity: "
                f"{humidity}%\n"

                f"Wind: "
                f"{wind_speed} km/h\n\n"

                f"Advice:\n"

                + "\n".join(advisories)
            )

        elif intent == "alert":

            answer = (
                f"⚠️ Weather alert information "
                f"for {location['name']}:\n\n"

                f"Current condition: "
                f"{current_description}\n"

                f"Temperature: "
                f"{temperature}°C\n"

                f"Wind speed: "
                f"{wind_speed} km/h\n"

                f"Precipitation: "
                f"{precipitation} mm\n\n"

                f"Advisory:\n"

                + "\n".join(advisories)
            )

        elif time_period == "week":

            answer = (
                f"📅 7-Day Forecast for "
                f"{location['name']}:\n\n"
            )

            for i in range(
                min(7, len(dates))
            ):

                date = dates[i]

                minimum = (
                    min_temperatures[i]
                    if i < len(min_temperatures)
                    else "N/A"
                )

                maximum = (
                    max_temperatures[i]
                    if i < len(max_temperatures)
                    else "N/A"
                )

                rain = (
                    rain_probabilities[i]
                    if i < len(rain_probabilities)
                    else "N/A"
                )

                code = (
                    daily_weather_codes[i]
                    if i < len(daily_weather_codes)
                    else None
                )

                description = describe_weather(
                    code
                )

                answer += (
                    f"📅 {date}\n"
                    f"{description}\n"
                    f"🌡️ {minimum}°C - "
                    f"{maximum}°C\n"
                    f"🌧️ Rain probability: "
                    f"{rain}%\n\n"
                )

        else:

            answer = (
                f"🌤️ Here is the current "
                f"weather in "
                f"{location['name']}:\n\n"

                f"Condition: "
                f"{current_description}\n"

                f"🌡️ Temperature: "
                f"{temperature}°C\n"

                f"🌡️ Feels like: "
                f"{feels_like}°C\n"

                f"💧 Humidity: "
                f"{humidity}%\n"

                f"💨 Wind: "
                f"{wind_speed} km/h\n"

                f"🌧️ Precipitation: "
                f"{precipitation} mm"
            )

        # ====================================================
        # RETURN
        # ====================================================

        return {

            "location": location,

            "weather": weather_data,

            "answer": answer,

            "intent": intent,

            "time": time_period,

            "advisories": advisories

        }

    except HTTPException:
        raise

    except Exception as e:

        print(
            "CHAT ERROR:",
            e
        )

        raise HTTPException(
            status_code=500,
            detail=(
                f"Chat processing failed: "
                f"{str(e)}"
            )
        )