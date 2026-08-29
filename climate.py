# ============================================================
# climate.py
# Historical Climate / Rainfall Analysis
# ============================================================

import os
import pandas as pd


# ============================================================
# CSV LOCATION
# ============================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CSV_FILE = os.path.join(
    BASE_DIR,
    "Historical_rain.csv"
)


# ============================================================
# CITY → METEOROLOGICAL SUBDIVISION
# ============================================================

CITY_TO_SUBDIVISION = {

    # Tamil Nadu
    "chennai": "Tamil Nadu",
    "coimbatore": "Tamil Nadu",
    "madurai": "Tamil Nadu",
    "salem": "Tamil Nadu",
    "tiruchirappalli": "Tamil Nadu",
    "trichy": "Tamil Nadu",
    "tirunelveli": "Tamil Nadu",
    "vellore": "Tamil Nadu",
    "thoothukudi": "Tamil Nadu",
    "tuticorin": "Tamil Nadu",

    # Kerala
    "kochi": "Kerala",
    "cochin": "Kerala",
    "thiruvananthapuram": "Kerala",
    "trivandrum": "Kerala",
    "kozhikode": "Kerala",

    # Karnataka
    "bengaluru": "South Interior Karnataka",
    "bangalore": "South Interior Karnataka",
    "mysuru": "South Interior Karnataka",
    "mysore": "South Interior Karnataka",
    "mangalore": "Coastal Karnataka",
    "mangaluru": "Coastal Karnataka",

    # Maharashtra
    "mumbai": "Konkan & Goa",
    "thane": "Konkan & Goa",
    "pune": "Madhya Maharashtra",
    "nashik": "Madhya Maharashtra",

    # Goa
    "goa": "Konkan & Goa",
    "panaji": "Konkan & Goa",

    # Telangana
    "hyderabad": "Telangana",
    "warangal": "Telangana",

    # Andhra Pradesh
    "vijayawada": "Coastal Andhra Pradesh",
    "visakhapatnam": "Coastal Andhra Pradesh",
    "vizag": "Coastal Andhra Pradesh",

    # Gujarat
    "ahmedabad": "Gujarat Region",
    "vadodara": "Gujarat Region",

    # Rajasthan
    "jaipur": "East Rajasthan",
    "jodhpur": "West Rajasthan",
    "udaipur": "East Rajasthan",

    # Uttar Pradesh
    "lucknow": "East Uttar Pradesh",
    "kanpur": "East Uttar Pradesh",
    "agra": "West Uttar Pradesh",
    "varanasi": "East Uttar Pradesh",

    # Madhya Pradesh
    "indore": "West Madhya Pradesh",

    # Odisha
    "bhubaneswar": "Orissa",

    # Bihar
    "patna": "Bihar",

    # Jharkhand
    "ranchi": "Jharkhand",

    # Assam / Northeast
    "guwahati": "Assam & Meghalaya",

    # Punjab
    "amritsar": "Punjab",

    # Haryana / Delhi
    "delhi": "Haryana Delhi & Chandigarh",
    "new delhi": "Haryana Delhi & Chandigarh",

    # Chandigarh
    "chandigarh": "Haryana Delhi & Chandigarh",

    # Uttarakhand
    "dehradun": "Uttarakhand",
}


# ============================================================
# LOAD DATASET
# ============================================================

def load_dataset():

    if not os.path.exists(CSV_FILE):

        raise FileNotFoundError(
            f"Historical rainfall dataset not found: {CSV_FILE}"
        )

    df = pd.read_csv(CSV_FILE)

    # --------------------------------------------------------
    # Clean column names
    # --------------------------------------------------------

    df.columns = [
        str(column).strip().upper()
        for column in df.columns
    ]

    # --------------------------------------------------------
    # Check required columns
    # --------------------------------------------------------

    required_columns = [
        "SUBDIVISION",
        "YEAR",
        "ANNUAL"
    ]

    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:

        raise ValueError(
            "Missing required columns in Historical_rain.csv: "
            + ", ".join(missing_columns)
        )

    # --------------------------------------------------------
    # Clean subdivision
    # --------------------------------------------------------

    df["SUBDIVISION"] = (
        df["SUBDIVISION"]
        .astype(str)
        .str.strip()
    )

    # --------------------------------------------------------
    # Convert YEAR
    # --------------------------------------------------------

    df["YEAR"] = pd.to_numeric(
        df["YEAR"],
        errors="coerce"
    )

    # --------------------------------------------------------
    # Convert rainfall columns
    # --------------------------------------------------------

    rainfall_columns = [
        "JAN",
        "FEB",
        "MAR",
        "APR",
        "MAY",
        "JUN",
        "JUL",
        "AUG",
        "SEP",
        "OCT",
        "NOV",
        "DEC",
        "ANNUAL"
    ]

    for column in rainfall_columns:

        if column in df.columns:

            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

    # --------------------------------------------------------
    # Remove invalid rows
    # --------------------------------------------------------

    df = df.dropna(
        subset=["YEAR", "ANNUAL"]
    )

    df["YEAR"] = df["YEAR"].astype(int)

    return df


# ============================================================
# GET SUBDIVISION
# ============================================================

def get_subdivision(city):

    if not city:
        return None

    city = str(city).lower().strip()

    return CITY_TO_SUBDIVISION.get(city)


# ============================================================
# GET CITY DATA
# ============================================================

def get_city_data(city):

    subdivision = get_subdivision(city)

    if not subdivision:
        return None

    df = load_dataset()

    city_data = df[
        df["SUBDIVISION"]
        .str.lower()
        == subdivision.lower()
    ].copy()

    if city_data.empty:
        return None

    city_data = city_data.sort_values(
        by="YEAR"
    )

    return city_data


# ============================================================
# RAINFALL FOR SPECIFIC YEAR
# ============================================================

def rainfall_for_year(city, year):

    data = get_city_data(city)

    if data is None:
        return None

    try:
        year = int(year)
    except (ValueError, TypeError):
        return None

    row = data[
        data["YEAR"] == year
    ]

    if row.empty:
        return None

    rainfall = row.iloc[0]["ANNUAL"]

    if pd.isna(rainfall):
        return None

    return {
        "city": str(city).title(),
        "subdivision": get_subdivision(city),
        "year": year,
        "rainfall_mm": float(rainfall)
    }


# ============================================================
# AVERAGE ANNUAL RAINFALL
# ============================================================

def average_annual_rainfall(city):

    data = get_city_data(city)

    if data is None:
        return None

    average = data["ANNUAL"].mean()

    if pd.isna(average):
        return None

    return {
        "city": str(city).title(),
        "subdivision": get_subdivision(city),
        "average_annual_rainfall_mm": round(
            float(average),
            2
        )
    }


# ============================================================
# HIGHEST RAINFALL YEAR
# ============================================================

def highest_rainfall_year(city):

    data = get_city_data(city)

    if data is None:
        return None

    if data["ANNUAL"].dropna().empty:
        return None

    row = data.loc[
        data["ANNUAL"].idxmax()
    ]

    return {
        "city": str(city).title(),
        "subdivision": get_subdivision(city),
        "year": int(row["YEAR"]),
        "rainfall_mm": float(row["ANNUAL"])
    }


# ============================================================
# LOWEST RAINFALL YEAR
# ============================================================

def lowest_rainfall_year(city):

    data = get_city_data(city)

    if data is None:
        return None

    if data["ANNUAL"].dropna().empty:
        return None

    row = data.loc[
        data["ANNUAL"].idxmin()
    ]

    return {
        "city": str(city).title(),
        "subdivision": get_subdivision(city),
        "year": int(row["YEAR"]),
        "rainfall_mm": float(row["ANNUAL"])
    }


# ============================================================
# RAINFALL TREND
# ============================================================

def rainfall_trend(city):

    data = get_city_data(city)

    if data is None:
        return None

    data = data.dropna(
        subset=["YEAR", "ANNUAL"]
    )

    if len(data) < 2:
        return None

    x = data["YEAR"].astype(float)
    y = data["ANNUAL"].astype(float)

    denominator = (
        (x - x.mean()) ** 2
    ).sum()

    if denominator == 0:
        return None

    slope = float(
        (
            (x - x.mean())
            *
            (y - y.mean())
        ).sum()
        /
        denominator
    )

    # --------------------------------------------------------
    # Classify trend
    # --------------------------------------------------------

    if slope > 1:
        trend = "Increasing"

    elif slope < -1:
        trend = "Decreasing"

    else:
        trend = "Relatively stable"

    return {
        "city": str(city).title(),
        "subdivision": get_subdivision(city),
        "trend": trend,
        "slope_mm_per_year": round(
            slope,
            3
        ),
        "start_year": int(
            data["YEAR"].min()
        ),
        "end_year": int(
            data["YEAR"].max()
        )
    }


# ============================================================
# YEARLY RAINFALL
# ============================================================

def yearly_rainfall(city):

    data = get_city_data(city)

    if data is None:
        return None

    result = []

    for _, row in data.iterrows():

        if pd.isna(row["YEAR"]) or pd.isna(row["ANNUAL"]):
            continue

        result.append({
            "year": int(row["YEAR"]),
            "rainfall_mm": float(row["ANNUAL"])
        })

    return {
        "city": str(city).title(),
        "subdivision": get_subdivision(city),
        "data": result
    }


# ============================================================
# MONTHLY RAINFALL FOR A YEAR
# ============================================================

def monthly_rainfall(city, year):

    data = get_city_data(city)

    if data is None:
        return None

    try:
        year = int(year)
    except (ValueError, TypeError):
        return None

    row = data[
        data["YEAR"] == year
    ]

    if row.empty:
        return None

    row = row.iloc[0]

    months = [
        "JAN",
        "FEB",
        "MAR",
        "APR",
        "MAY",
        "JUN",
        "JUL",
        "AUG",
        "SEP",
        "OCT",
        "NOV",
        "DEC"
    ]

    result = {}

    for month in months:

        if month not in row.index:
            result[month] = None
            continue

        value = row[month]

        if pd.isna(value):
            result[month] = None
        else:
            result[month] = float(value)

    return {
        "city": str(city).title(),
        "subdivision": get_subdivision(city),
        "year": year,
        "monthly_rainfall_mm": result
    }


# ============================================================
# AVAILABLE YEARS
# ============================================================

def available_years(city):

    data = get_city_data(city)

    if data is None:
        return None

    years = sorted(
        data["YEAR"]
        .dropna()
        .astype(int)
        .unique()
        .tolist()
    )

    return {
        "city": str(city).title(),
        "subdivision": get_subdivision(city),
        "years": years
    }
# ============================================================
# COMPARE TWO YEARS
# ============================================================

def compare_years(city, year1, year2):

    first = rainfall_for_year(
        city,
        year1
    )

    second = rainfall_for_year(
        city,
        year2
    )

    if first is None or second is None:
        return None

    difference = (
        second["rainfall_mm"]
        -
        first["rainfall_mm"]
    )

    if first["rainfall_mm"] != 0:

        percentage = (
            difference
            /
            first["rainfall_mm"]
            *
            100
        )

    else:

        percentage = None

    return {

        "city": str(city).title(),

        "subdivision":
            get_subdivision(city),

        "year1":
            first["year"],

        "rainfall_year1_mm":
            first["rainfall_mm"],

        "year2":
            second["year"],

        "rainfall_year2_mm":
            second["rainfall_mm"],

        "difference_mm":
            round(
                difference,
                2
            ),

        "percentage_change":
            (
                round(
                    percentage,
                    2
                )
                if percentage is not None
                else None
            )

    }

# ============================================================
# COMPLETE CLIMATE SUMMARY
# ============================================================

def climate_summary(city):

    average = average_annual_rainfall(city)

    highest = highest_rainfall_year(city)

    lowest = lowest_rainfall_year(city)

    trend = rainfall_trend(city)

    yearly = yearly_rainfall(city)

    if (
        average is None
        or highest is None
        or lowest is None
        or trend is None
        or yearly is None
    ):
        return None

    return {

        "city": str(city).title(),

        "subdivision":
            get_subdivision(city),

        "average_annual_rainfall_mm":
            average[
                "average_annual_rainfall_mm"
            ],

        "highest_rainfall_year":
            highest,

        "lowest_rainfall_year":
            lowest,

        "trend":
            trend,

        "yearly_data":
            yearly["data"]
    }