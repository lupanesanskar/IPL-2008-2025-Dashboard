import pandas as pd
import plotly.express as px
import streamlit as st
from data_utils import CURRENT_TEAMS, load_data

st.set_page_config(
    page_title="IPL Analysis 2008-2025",
    page_icon="🏏",
    layout="wide",
)
NAVY = "#1B4F72"
LIGHT = "#D5D8DC"
ACCENT = "#E67E22"

# ---------------- data
df_all = load_data()

#  --------------- sidebar
st.sidebar.title("IPL Analysis (2008-2025)")
st.sidebar.caption("Filters apply to every chart on this page.")

min_year, max_year = int(df_all["year"].min()), int(df_all["year"].max())
year_range = st.sidebar.slider(
    "Seasons", min_year, max_year, (min_year, max_year), step=1
)

df = df_all[df_all["year"].between(*year_range)].copy()
if df.empty:
    st.warning("No matches in the selected range.")
    st.stop()

decided = df[df["winner"].notna() & (df["winner"] != "no result")]

# ---------------------header
st.title("IPL Analysis Dashboard")
st.caption(
    f"Indian Premier League · {year_range[0]}–{year_range[1]} · "
    f"{len(df):,} matches in the selected seasons"
)

# -------------- KPIs
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Matches", f"{len(df):,}")
c2.metric("Seasons", df["year"].nunique())
c3.metric("Stadiums", df["venue"].nunique())
c4.metric("Teams (current)", len([t for t in CURRENT_TEAMS if t in set(df["team1"]) | set(df["team2"])]))
toss_pct = (decided["toss_winner"] == decided["winner"]).mean() * 100 if len(decided) else 0
c5.metric("Toss winner won match", f"{toss_pct:.1f}%")

st.divider()

# ---------------------- row 1: win % + result type
left, right = st.columns([1.2, 1])

with left:
    st.subheader("Team winning percentage")
    played = decided["team1"].value_counts().add(decided["team2"].value_counts(), fill_value=0)
    wins = decided["winner"].value_counts()
    teams_in_range = [t for t in CURRENT_TEAMS if played.get(t, 0) > 0]
    win_rate = (
        (wins.reindex(teams_in_range).fillna(0) / played.reindex(teams_in_range) * 100)
        .round(2)
        .sort_values()
    )
    fig = px.bar(
        x=win_rate.values,
        y=win_rate.index,
        orientation="h",
        text=win_rate.values,
        labels={"x": "Win percentage (%)", "y": ""},
    )
    fig.update_traces(marker_color=NAVY, texttemplate="%{text:.2f}%", textposition="outside")
    fig.update_layout(
        template="plotly_white",
        height=430,
        margin=dict(t=10, b=10, l=10, r=40),
        xaxis_range=[0, max(win_rate.max() * 1.15, 10)],
    )
    st.plotly_chart(fig, width="stretch")
    st.caption("Wins ÷ decided matches played, current 10 franchises only "
               "(Deccan Chargers counted under Sunrisers Hyderabad).")

with right:
    st.subheader("How matches are won")
    result = df["result"].replace({"wickets": "Chased (won by wickets)", "runs": "Defended (won by runs)"})
    result = result.value_counts()
    fig = px.pie(
        names=result.index,
        values=result.values,
        hole=0.55,
        color_discrete_sequence=[NAVY, ACCENT, "#7F8C8D", "#AAB7B8", "#D5D8DC"],
    )
    fig.update_traces(textinfo="percent", marker=dict(line=dict(color="#FFFFFF", width=2)))
    fig.update_layout(
        template="plotly_white",
        height=430,
        margin=dict(t=10, b=10, l=10, r=10),
        legend=dict(orientation="h", y=-0.05),
    )
    st.plotly_chart(fig, width="stretch")

st.divider()

# ------------------- row 2: toss
left, right = st.columns(2)

with left:
    st.subheader("Does winning the toss help?")
    toss_impact = (
        (decided["toss_winner"] == decided["winner"])
        .map({True: "Won toss & match", False: "Lost toss & won match"})
        .value_counts()
    )
    fig = px.pie(
        names=toss_impact.index,
        values=toss_impact.values,
        hole=0.55,
        color=toss_impact.index,
        color_discrete_map={"Won toss & match": NAVY, "Lost toss & won match": LIGHT},
    )
    fig.update_traces(
        textposition="outside",
        textinfo="label+percent+value",
        marker=dict(line=dict(color="#FFFFFF", width=3)),
    )
    fig.update_layout(
        template="plotly_white",
        showlegend=False,
        height=430,
        margin=dict(t=30, b=30, l=40, r=40),
        annotations=[dict(text=f"<b>{len(decided):,}</b><br>decided matches",
                          x=0.5, y=0.5, showarrow=False, font=dict(size=16))],
    )
    st.plotly_chart(fig, width="stretch")

with right:
    st.subheader("Toss winners' decision")
    toss_dec = decided["toss_decision"].value_counts()
    won_after = decided[decided["toss_winner"] == decided["winner"]]["toss_decision"].value_counts()
    tbl = pd.DataFrame({
        "Chosen by toss winners": toss_dec,
        "Of those, matches won": won_after,
    }).fillna(0).astype(int)
    tbl.index = tbl.index.str.capitalize()
    tbl["Win % after choosing"] = (tbl["Of those, matches won"] / tbl["Chosen by toss winners"] * 100).round(1)
    tbl = tbl.reset_index().rename(columns={"toss_decision": "Decision", "index": "Decision"})
    fig = px.bar(
        tbl, x="Decision", y=["Chosen by toss winners", "Of those, matches won"],
        barmode="group", color_discrete_sequence=[NAVY, ACCENT],
    )
    fig.update_layout(
        template="plotly_white", height=430, yaxis_title="Matches", legend_title_text="",
        margin=dict(t=10, b=10, l=10, r=10), legend=dict(orientation="h", y=-0.15),
    )
    st.plotly_chart(fig, width="stretch")

st.divider()

# ------------------ row 3: venues + seasons
left, right = st.columns(2)

with left:
    st.subheader("Busiest stadiums")
    top_venues = df["venue"].value_counts().head(10).sort_values()
    fig = px.bar(x=top_venues.values, y=top_venues.index, orientation="h",
                 labels={"x": "Matches hosted", "y": ""})
    fig.update_traces(marker_color=NAVY)
    fig.update_layout(template="plotly_white", height=420, margin=dict(t=10, b=10, l=10, r=10))
    st.plotly_chart(fig, width="stretch")

with right:
    st.subheader("Matches per season")
    per_year = df.groupby("year").size().reset_index(name="Matches")
    fig = px.bar(per_year, x="year", y="Matches", labels={"year": "Season"})
    fig.update_traces(marker_color=ACCENT)
    fig.update_layout(template="plotly_white", height=420, margin=dict(t=10, b=10, l=10, r=10))
    fig.update_xaxes(dtick=1)
    st.plotly_chart(fig, width="stretch")


