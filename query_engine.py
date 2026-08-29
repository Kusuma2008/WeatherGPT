# ============================================================
# query_engine.py
# WeatherGPT Natural Language Query Engine
# ============================================================


# ============================================================
# WEATHER WORDS
# ============================================================

RAIN_WORDS = [
    "rain",
    "rainfall",
    "raining",
    "rainy",
    "precipitation",
    "showers",
    "umbrella",
    "drizzle"
]


TEMPERATURE_WORDS = [
    "temperature",
    "temp",
    "hot",
    "cold",
    "heat",
    "degrees",
    "warm",
    "cool"
]


HUMIDITY_WORDS = [
    "humidity",
    "humid",
    "moisture"
]


WIND_WORDS = [
    "wind",
    "windy",
    "breeze",
    "gust",
    "gusts"
]


WEATHER_WORDS = [
    "weather",
    "conditions",
    "outside"
]


ALERT_WORDS = [
    "alert",
    "alerts",
    "warning",
    "warnings",
    "danger",
    "storm"
]


ADVISORY_WORDS = [
    "advice",
    "advisory",
    "advisories",
    "should i",
    "should we",
    "recommend",
    "recommendation",
    "precaution",
    "precautions",
    "safe",
    "safety"
]


# ============================================================
# HISTORICAL / CLIMATE WORDS
# ============================================================

HISTORICAL_WORDS = [

    "historical",
    "history",
    "historic",
    "past",
    "previous",
    "recorded",
    "record",
    "historically",
    "long term",
    "long-term",
    "climate",
    "trend",
    "trends",
    "average",
    "annual rainfall",
    "yearly rainfall",
    "monthly rainfall",
    "historical rainfall",
    "historical weather"
]


# ============================================================
# CLIMATE QUESTION TYPES
# ============================================================

HIGHEST_WORDS = [
    "highest",
    "maximum",
    "max",
    "most rainfall",
    "wettest"
]


LOWEST_WORDS = [
    "lowest",
    "minimum",
    "min",
    "least rainfall",
    "driest"
]


COMPARE_WORDS = [
    "compare",
    "comparison",
    "difference",
    "between",
    "versus",
    "vs"
]


AVERAGE_WORDS = [
    "average",
    "mean"
]


TREND_WORDS = [
    "trend",
    "increasing",
    "decreasing",
    "increase",
    "decrease",
    "rising",
    "falling"
]


# ============================================================
# CITY ALIASES
# ============================================================

CITY_ALIASES = {

    "chennai": "chennai",

    "madras": "chennai",

    "mumbai": "mumbai",

    "bombay": "mumbai",

    "delhi": "delhi",

    "new delhi": "new delhi",

    "bengaluru": "bengaluru",

    "bangalore": "bengaluru",

    "hyderabad": "hyderabad",

    "kolkata": "kolkata",

    "calcutta": "kolkata",

    "pune": "pune",

    "ahmedabad": "ahmedabad",

    "jaipur": "jaipur",

    "lucknow": "lucknow",

    "kochi": "kochi",

    "cochin": "kochi",

    "bhubaneswar": "bhubaneswar",

    "goa": "goa",

    "panaji": "panaji",

    "patna": "patna",

    "surat": "surat",

    "indore": "indore",

    "nagpur": "nagpur",

    "chandigarh": "chandigarh",

    "coimbatore": "coimbatore",

    "madurai": "madurai",

    "visakhapatnam": "visakhapatnam",

    "vizag": "visakhapatnam",

    "vijayawada": "vijayawada",

    "mysuru": "mysuru",

    "mysore": "mysuru",

    "mangalore": "mangalore",

    "mangaluru": "mangalore",

    "thiruvananthapuram":
        "thiruvananthapuram",

    "trivandrum":
        "thiruvananthapuram",

    "vadodara": "vadodara",

    "nashik": "nashik",

    "agra": "agra",

    "varanasi": "varanasi",

    "kanpur": "kanpur",

    "ranchi": "ranchi",

    "guwahati": "guwahati",

    "dehradun": "dehradun",

    "amritsar": "amritsar",

    "jodhpur": "jodhpur",

    "udaipur": "udaipur"
}


# ============================================================
# DETECT CITY
# ============================================================

def detect_city(question):

    question = question.lower().strip()

    # Longer city names first
    aliases = sorted(
        CITY_ALIASES.keys(),
        key=len,
        reverse=True
    )

    for city in aliases:

        # Word-based matching
        if city in question:

            return CITY_ALIASES[city]

    return None


# ============================================================
# EXTRACT YEARS
# ============================================================

def extract_years(question):

    import re

    matches = re.findall(
        r"\b(19\d{2}|20\d{2})\b",
        question
    )

    return [
        int(year)
        for year in matches
    ]


# ============================================================
# DETECT TIME
# ============================================================

def detect_time(question):

    question = question.lower()

    if any(
        word in question
        for word in [
            "tomorrow",
            "next day"
        ]
    ):

        return "tomorrow"


    if any(
        word in question
        for word in [
            "this week",
            "next 7 days",
            "next seven days",
            "7 days",
            "seven days",
            "weekly",
            "week forecast",
            "forecast for the week"
        ]
    ):

        return "week"


    if any(
        word in question
        for word in [
            "today",
            "now",
            "currently",
            "right now",
            "at the moment"
        ]
    ):

        return "today"


    years = extract_years(question)

    if len(years) == 1:

        return "historical_year"


    if len(years) >= 2:

        return "historical_comparison"


    return "today"


# ============================================================
# DETECT CLIMATE QUERY
# ============================================================

def detect_climate_query(question):

    question = question.lower().strip()

    years = extract_years(question)

    # Highest rainfall
    if any(
        word in question
        for word in HIGHEST_WORDS
    ):

        if (
            "rain" in question
            or "rainfall" in question
            or "wettest" in question
        ):

            return "highest"


    # Lowest rainfall
    if any(
        word in question
        for word in LOWEST_WORDS
    ):

        if (
            "rain" in question
            or "rainfall" in question
            or "driest" in question
        ):

            return "lowest"


    # Comparison
    if len(years) >= 2:

        if any(
            word in question
            for word in COMPARE_WORDS
        ):

            return "compare"


        if (
            "rainfall" in question
            or "rain" in question
        ):

            return "compare"


    # Average
    if any(
        word in question
        for word in AVERAGE_WORDS
    ):

        if (
            "rain" in question
            or "rainfall" in question
            or "climate" in question
        ):

            return "average"


    # Trend
    if any(
        word in question
        for word in TREND_WORDS
    ):

        if (
            "rain" in question
            or "rainfall" in question
            or "climate" in question
        ):

            return "trend"


    # Historical rainfall
    if (
        "historical rainfall" in question
        or "historical rain" in question
        or "past rainfall" in question
    ):

        if len(years) == 1:

            return "year"

        return "summary"


    # Specific year
    if len(years) == 1:

        if (
            "rain" in question
            or "rainfall" in question
            or "weather" in question
        ):

            return "year"


    # General historical question
    if any(
        word in question
        for word in HISTORICAL_WORDS
    ):

        return "summary"


    return None


# ============================================================
# DETECT INTENT
# ============================================================

def detect_intent(question):

    question = question.lower().strip()

    climate_query = detect_climate_query(
        question
    )

    if climate_query:

        return "climate"


    if any(
        word in question
        for word in ADVISORY_WORDS
    ):

        return "advisory"


    if any(
        word in question
        for word in ALERT_WORDS
    ):

        return "alert"


    if any(
        word in question
        for word in TEMPERATURE_WORDS
    ):

        return "temperature"


    if any(
        word in question
        for word in HUMIDITY_WORDS
    ):

        return "humidity"


    if any(
        word in question
        for word in WIND_WORDS
    ):

        return "wind"


    if any(
        word in question
        for word in RAIN_WORDS
    ):

        return "rain"


    if any(
        word in question
        for word in WEATHER_WORDS
    ):

        return "weather"


    return "general"


# ============================================================
# UNDERSTAND QUESTION
# ============================================================

def understand_question(question):

    question = question.lower().strip()

    years = extract_years(
        question
    )

    city = detect_city(
        question
    )

    climate_query = detect_climate_query(
        question
    )

    return {

        "intent":
            detect_intent(question),

        "time":
            detect_time(question),

        "city":
            city,

        "canonical_city":
            city,

        "climate_query":
            climate_query,

        "years":
            years

    }