"""Data loading + cleaning for the IPL app.

All cleaning steps are taken from IPL.ipynb. Future pages (e.g. team analysis)
can simply `from data_utils import load_data, CURRENT_TEAMS`.
"""
from pathlib import Path

import pandas as pd
import streamlit as st

DATA_PATH = Path(__file__).parent / "data" / "ipl_2008_to_2025.csv"

TEAM_MAPPING = {
    "Delhi Daredevils": "Delhi Capitals",
    "Kings XI Punjab": "Punjab Kings",
    "Royal Challengers Bangalore": "Royal Challengers Bengaluru",
    "Rising Pune Supergiants": "Rising Pune Supergiant",
    "Deccan Chargers": "Sunrisers Hyderabad",  # as in the notebook (merged with SRH)
}

VENUE_MAPPING = {
    "Feroz Shah Kotla": "Arun Jaitley Stadium",
    "Arun Jaitley Stadium, Delhi": "Arun Jaitley Stadium",
    "M.Chinnaswamy Stadium": "M Chinnaswamy Stadium",
    "M Chinnaswamy Stadium, Bengaluru": "M Chinnaswamy Stadium",
    "MA Chidambaram Stadium, Chepauk": "MA Chidambaram Stadium",
    "MA Chidambaram Stadium, Chepauk, Chennai": "MA Chidambaram Stadium",
    "Wankhede Stadium, Mumbai": "Wankhede Stadium",
    "Eden Gardens, Kolkata": "Eden Gardens",
    "Sawai Mansingh Stadium, Jaipur": "Sawai Mansingh Stadium",
    "Rajiv Gandhi International Stadium, Uppal": "Rajiv Gandhi International Stadium",
    "Rajiv Gandhi International Stadium, Uppal, Hyderabad": "Rajiv Gandhi International Stadium",
    "Punjab Cricket Association Stadium, Mohali": "Punjab Cricket Association IS Bindra Stadium",
    "Punjab Cricket Association IS Bindra Stadium, Mohali": "Punjab Cricket Association IS Bindra Stadium",
    "Punjab Cricket Association IS Bindra Stadium, Mohali, Chandigarh": "Punjab Cricket Association IS Bindra Stadium",
    "Brabourne Stadium, Mumbai": "Brabourne Stadium",
    "Sardar Patel Stadium, Motera": "Narendra Modi Stadium",
    "Narendra Modi Stadium, Ahmedabad": "Narendra Modi Stadium",
    "Sheikh Zayed Stadium": "Zayed Cricket Stadium, Abu Dhabi",
    "Maharaja Yadavindra Singh International Cricket Stadium, Mullanpur": "Maharaja Yadavindra Singh International Cricket Stadium, New Chandigarh",
    "Dr. Y.S. Rajasekhara Reddy ACA-VDCA Cricket Stadium, Visakhapatnam": "Dr. Y.S. Rajasekhara Reddy ACA-VDCA Cricket Stadium",
    "Dr DY Patil Sports Academy, Mumbai": "Dr DY Patil Sports Academy",
    "Himachal Pradesh Cricket Association Stadium, Dharamsala": "Himachal Pradesh Cricket Association Stadium",
    "Maharashtra Cricket Association Stadium, Pune": "Maharashtra Cricket Association Stadium",
    "Zayed Cricket Stadium, Abu Dhabi": "Zayed Cricket Stadium",
}

CITY_MAPPING = {
    "Sharjah Cricket Stadium": "Sharjah",
    "Dubai International Cricket Stadium": "Dubai",
    "Zayed Cricket Stadium, Abu Dhabi": "Abu Dhabi",
    "M Chinnaswamy Stadium": "Bengaluru",
    "Punjab Cricket Association IS Bindra Stadium": "Chandigarh",
}

# Winners that were missing in the raw CSV (row index -> winner), from the notebook.
WINNER_FIXES = {
    66: "Rajasthan Royals", 130: "Punjab Kings", 241: "no result",
    327: "Sunrisers Hyderabad", 342: "Royal Challengers Bengaluru",
    416: "Rajasthan Royals", 475: "Punjab Kings", 485: "no result",
    511: "no result", 610: "Mumbai Indians", 704: "Delhi Capitals",
    744: "no result", 746: "Mumbai Indians", 757: "Delhi Capitals",
    765: "Royal Challengers Bengaluru", 790: "Kolkata Knight Riders",
    791: "Punjab Kings", 835: "Delhi Capitals", 994: "no result",
    1126: "Delhi Capitals", 1138: "no result", 1149: "no result",
    1152: "no result",
}

CURRENT_TEAMS = [
    "Gujarat Titans",
    "Chennai Super Kings",
    "Mumbai Indians",
    "Lucknow Super Giants",
    "Kolkata Knight Riders",
    "Royal Challengers Bengaluru",
    "Rajasthan Royals",
    "Sunrisers Hyderabad",
    "Punjab Kings",
    "Delhi Capitals",
]


@st.cache_data(show_spinner="Loading IPL data...")
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH)

    # Standardise team names
    team_cols = ["team1", "team2", "toss_winner", "winner"]
    df[team_cols] = df[team_cols].replace(TEAM_MAPPING)

    # Standardise venues, fill cities
    df["venue"] = df["venue"].replace(VENUE_MAPPING)
    df["city"] = df["city"].fillna(df["venue"].map(CITY_MAPPING))
    df["city"] = df["city"].replace({"Bangalore": "Bengaluru"})

    # Types
    df["match_date"] = pd.to_datetime(df["match_date"])
    df["target_overs"] = pd.to_numeric(df["target_overs"], errors="coerce")
    df["year"] = df["match_date"].dt.year

    # Strip whitespace in text columns
    str_cols = df.select_dtypes(include=["object", "string"]).columns
    df[str_cols] = df[str_cols].apply(lambda s: s.str.strip())

    # Fill missing winners (done after the replace so names are already standardised)
    for idx, winner in WINNER_FIXES.items():
        df.loc[idx, "winner"] = winner

    return df
