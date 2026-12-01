import streamlit as st
import pandas as pd
import plotly.express as px

# ==========================================
# SIDELINE SYNC - PLAYER DATABASE
# ==========================================

st.set_page_config(
    page_title="Sideline Sync | VT Hockey",
    page_icon="🏒",
    layout="wide"
)

# COLORS
NAVY = "#101827"
SIDEBAR = "#172235"
CARD = "#202D40"
MAROON = "#861F41"
ROSE = "#C7A4B5"
WHITE = "#F5F7FA"

# ==========================================
# CUSTOM DESIGN
# ==========================================

st.markdown("""
<style>
    .stApp {
        background-color: #101827;
        color: #F5F7FA;
    }

    [data-testid="stSidebar"] {
        background-color: #172235;
    }

    [data-testid="stMetric"] {
        background-color: #202D40;
        border: 1px solid #344258;
        padding: 17px;
        border-radius: 12px;
    }

    [data-testid="stMetricLabel"] {
        color: #C7A4B5;
    }

    [data-testid="stMetricValue"] {
        color: #F5F7FA;
    }

    h1, h2, h3 {
        color: #F5F7FA;
    }

    .main-title {
        font-size: 36px;
        font-weight: 800;
        color: white;
    }

    .subtitle {
        color: #C7A4B5;
        font-size: 14px;
        margin-bottom: 25px;
    }

    .section-title {
        font-size: 23px;
        font-weight: 700;
        border-bottom: 2px solid #861F41;
        padding-bottom: 8px;
        margin-top: 20px;
    }

    .player-card {
        background-color: #202D40;
        border: 1px solid #344258;
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 12px;
    }

    .stButton button {
        background-color: #861F41;
        color: white;
    }
</style>
""", unsafe_allow_html=True)


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown("# 🏒 SIDELINE SYNC")
    st.caption("VIRGINIA TECH HOCKEY ANALYTICS")

    st.divider()

    page = st.radio(
        "PLAYER DATABASE",
        [
            "Player Directory",
            "Player Profiles",
            "Skater Leaders",
            "Goalie Leaders",
            "Team Overview",
            "Next Game Preview",
            "Reporter Toolkit",
            "About the Data"
        ]
    )

    st.divider()

    st.markdown("### UPLOAD PLAYER DATA")

    uploaded_file = st.file_uploader(
        "Upload VT hockey stats CSV",
        type=["csv"]
    )

    st.caption(
        "Upload virginia_tech_hockey_2026_27_stats_2.csv"
    )

    st.markdown("### UPLOAD SCHEDULE DATA")
    schedule_file = st.file_uploader(
        "Upload cleaned VT schedule CSV",
        type=["csv"],
        key="schedule_upload"
    )
    st.caption("Upload vt_hockey_schedule_matchups_scores_v3.csv")


# ==========================================
# HEADER
# ==========================================

st.markdown(
    '<div class="main-title">SIDELINE SYNC 🏒</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">VIRGINIA TECH HOCKEY | PLAYER PERFORMANCE DATABASE</div>',
    unsafe_allow_html=True
)


# ==========================================
# LOAD CSV
# ==========================================

if uploaded_file is None:

    st.warning(
        "Upload your Virginia Tech hockey statistics CSV "
        "using the sidebar to open the player database."
    )

    st.markdown("### Getting Started")

    st.write(
        "Use the CSV file named "
        "`virginia_tech_hockey_2026_27_stats.csv`."
    )

    st.write(
        "Once uploaded, you can search the roster, "
        "view individual player profiles, and compare "
        "skater and goalie statistics."
    )

    st.stop()


try:
    df = pd.read_csv(uploaded_file)

except Exception as error:
    st.error(f"Could not read the CSV file: {error}")
    st.stop()

# Load the optional cleaned schedule. The app still works without it.
schedule_df = pd.DataFrame(columns=["VT vs Opponent", "Score"])
if schedule_file is not None:
    try:
        schedule_df = pd.read_csv(schedule_file)
    except Exception as error:
        st.warning(f"Could not read the schedule CSV: {error}")
else:
    st.info("Upload the cleaned schedule CSV to use Team Overview and Next Game Preview.")

# ==========================================
# CHECK CSV FORMAT
# ==========================================

required_columns = [
    "Player",
    "Position"
]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    st.error(
        "This CSV does not have the expected player database format. "
        "Please upload the Virginia Tech hockey stats CSV."
    )
    st.stop()


# Add optional columns if they are missing
optional_columns = [
    "Season",
    "Jersey_Number",
    "GP",
    "Goals",
    "Assists",
    "Points",
    "Points_Per_Game",
    "Penalty_Minutes",
    "GAA",
    "Save_Percentage",
    "Wins",
    "Losses",
    "Ties",
    "Shutouts",
    "Time_On_Ice_Minutes",
    "Saves",
    "Goals_Against",
    "Stats_Source"
]

for column in optional_columns:
    if column not in df.columns:
        df[column] = pd.NA


# Convert statistical columns to numbers
numeric_columns = [
    "Jersey_Number",
    "GP",
    "Goals",
    "Assists",
    "Points",
    "Points_Per_Game",
    "Penalty_Minutes",
    "GAA",
    "Save_Percentage",
    "Wins",
    "Losses",
    "Ties",
    "Shutouts",
    "Time_On_Ice_Minutes",
    "Saves",
    "Goals_Against"
]

for column in numeric_columns:
    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    )


# Clean player names and positions
df["Player"] = df["Player"].astype(str).str.strip()
df["Position"] = df["Position"].astype(str).str.strip().str.upper()

df = df[
    (df["Player"] != "") &
    (df["Player"].str.lower() != "nan")
].copy()

# Identify skaters and goalies
skaters = df[df["Position"].isin(["F", "D", "FORWARD", "DEFENSE"])].copy()
goalies = df[df["Position"].isin(["G", "GOALIE", "GOALTENDER"])].copy()

# Make position names easier to read
df["Position_Display"] = df["Position"].replace({
    "F": "Forward",
    "D": "Defense",
    "G": "Goalie",
    "GOALTENDER": "Goalie"
})

skaters["Position_Display"] = skaters["Position"].replace({
    "F": "Forward",
    "D": "Defense",
    "FORWARD": "Forward",
    "DEFENSE": "Defense"
})

goalies["Position_Display"] = "Goalie"


# ==========================================
# FORMATTING HELPERS
# ==========================================

def number_display(value):
    if pd.isna(value):
        return "—"
    return f"{int(value)}"


def decimal_display(value):
    if pd.isna(value):
        return "—"
    return f"{value:.2f}"


def percentage_display(value):
    if pd.isna(value):
        return "—"
    return f"{value * 100:.1f}%"


def player_metric(label, value):
    st.metric(label, value)


# ==========================================
# TEAM AND REPORTING HELPERS
# ==========================================

def parse_schedule(schedule):
    if schedule.empty:
        return pd.DataFrame(columns=["VT vs Opponent", "Score", "Opponent", "VT_Goals", "Opponent_Goals", "Result", "Played"])
    work = schedule.copy()
    work.columns = [str(c).strip() for c in work.columns]
    matchup_col = next((c for c in work.columns if c.lower() in ["vt vs opponent", "matchup", "game"]), work.columns[0])
    score_col = next((c for c in work.columns if c.lower() == "score"), None)
    work["VT vs Opponent"] = work[matchup_col].fillna("").astype(str).str.strip()
    work["Score"] = work[score_col].fillna("Not played").astype(str).str.strip() if score_col else "Not played"

    def opponent(matchup):
        value = matchup.replace("Virginia Tech", "VT").replace("Virginia Tech Hokies", "VT")
        if "VT vs " in value:
            return value.split("VT vs ", 1)[1].strip()
        if "vs VT" in value:
            return value.split("vs VT", 1)[0].strip()
        return value

    def score_parts(score):
        nums = pd.Series(str(score).replace("–", "-").replace("—", "-").split("-")).str.strip()
        if len(nums) >= 2:
            try:
                return int(float(nums.iloc[0])), int(float(nums.iloc[1]))
            except Exception:
                pass
        return pd.NA, pd.NA

    work["Opponent"] = work["VT vs Opponent"].map(opponent)
    parts = work["Score"].map(score_parts)
    work["VT_Goals"] = [p[0] for p in parts]
    work["Opponent_Goals"] = [p[1] for p in parts]
    work["Played"] = work["VT_Goals"].notna() & work["Opponent_Goals"].notna()
    work["Result"] = work.apply(
        lambda r: "W" if r["Played"] and r["VT_Goals"] > r["Opponent_Goals"]
        else ("L" if r["Played"] and r["VT_Goals"] < r["Opponent_Goals"]
        else ("T" if r["Played"] else "Upcoming")), axis=1)
    return work

schedule = parse_schedule(schedule_df)

def team_summary():
    played = schedule[schedule["Played"]].copy()
    wins = int((played["Result"] == "W").sum())
    losses = int((played["Result"] == "L").sum())
    ties = int((played["Result"] == "T").sum())
    gf = int(played["VT_Goals"].sum()) if not played.empty else 0
    ga = int(played["Opponent_Goals"].sum()) if not played.empty else 0
    return played, wins, losses, ties, gf, ga

def leader_text(column, label):
    valid = df.dropna(subset=[column]).sort_values(column, ascending=False)
    if valid.empty:
        return f"No {label.lower()} data available."
    row = valid.iloc[0]
    return f"{row['Player']} leads the team in {label.lower()} with {row[column]:.0f}."

# ==========================================
# PLAYER DIRECTORY
# ==========================================

if page == "Player Directory":

    st.markdown(
        '<div class="section-title">VIRGINIA TECH PLAYER DIRECTORY</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Browse the Virginia Tech hockey roster and available "
        "2026–27 season statistics."
    )

    c1, c2, c3 = st.columns(3)

    c1.metric("TOTAL PLAYERS", len(df))
    c2.metric("SKATERS", len(skaters))
    c3.metric("GOALTENDERS", len(goalies))

    st.divider()

    search = st.text_input(
        "🔎 Search for a player",
        placeholder="Enter a player's name..."
    )

    position_options = ["All Positions", "Forward", "Defense", "Goalie"]

    position_filter = st.selectbox(
        "Filter by position",
        position_options
    )

    filtered = df.copy()

    if search:
        filtered = filtered[
            filtered["Player"].str.contains(
                search,
                case=False,
                na=False
            )
        ]

    if position_filter != "All Positions":
        filtered = filtered[
            filtered["Position_Display"] == position_filter
        ]

    st.caption(f"Showing {len(filtered)} players")

    directory_columns = [
        "Jersey_Number",
        "Player",
        "Position_Display",
        "GP",
        "Goals",
        "Assists",
        "Points",
        "Points_Per_Game"
    ]

    directory = filtered[directory_columns].copy()

    directory = directory.rename(columns={
        "Jersey_Number": "#",
        "Position_Display": "Position",
        "GP": "GP",
        "Points_Per_Game": "Points / Game"
    })

    directory = directory.sort_values(
        ["Position", "Player"]
    )

    st.dataframe(
        directory,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download Player Directory",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="vt_hockey_player_directory.csv",
        mime="text/csv"
    )


# ==========================================
# INDIVIDUAL PLAYER PROFILES
# ==========================================

elif page == "Player Profiles":

    st.markdown(
        '<div class="section-title">INDIVIDUAL PLAYER PROFILES</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Select a Virginia Tech player to explore their "
        "individual season performance."
    )

    player_names = sorted(df["Player"].unique())

    selected_name = st.selectbox(
        "Select a player",
        player_names
    )

    player = df[
        df["Player"] == selected_name
    ].iloc[0]

    position = player["Position_Display"]

    jersey = number_display(player["Jersey_Number"])

    st.markdown(
        f"""
        <div class="player-card">
            <h2>#{jersey} {selected_name}</h2>
            <h4>{position} | Virginia Tech Hockey</h4>
            <p>Season: {player['Season']}</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("### Player Overview")

    if position == "Goalie":

        c1, c2, c3 = st.columns(3)

        c1.metric("Games Played", number_display(player["GP"]))
        c2.metric("Wins", number_display(player["Wins"]))
        c3.metric("Losses", number_display(player["Losses"]))

        c4, c5, c6 = st.columns(3)

        c4.metric("Save Percentage", percentage_display(player["Save_Percentage"]))
        c5.metric("Goals Against Average", decimal_display(player["GAA"]))
        c6.metric("Shutouts", number_display(player["Shutouts"]))

        st.markdown("### Additional Goalie Statistics")

        c7, c8, c9 = st.columns(3)

        c7.metric("Saves", number_display(player["Saves"]))
        c8.metric("Goals Against", number_display(player["Goals_Against"]))
        c9.metric("Time on Ice (Minutes)", number_display(player["Time_On_Ice_Minutes"]))

    else:

        c1, c2, c3 = st.columns(3)

        c1.metric("Games Played", number_display(player["GP"]))
        c2.metric("Goals", number_display(player["Goals"]))
        c3.metric("Assists", number_display(player["Assists"]))

        c4, c5, c6 = st.columns(3)

        c4.metric("Points", number_display(player["Points"]))
        c5.metric("Points Per Game", decimal_display(player["Points_Per_Game"]))
        c6.metric("Penalty Minutes", number_display(player["Penalty_Minutes"]))

    st.divider()

    st.markdown("### Player Information")

    info1, info2 = st.columns(2)

    info1.write(f"**Player:** {selected_name}")
    info1.write(f"**Jersey Number:** {jersey}")
    info2.write(f"**Position:** {position}")
    info2.write(f"**Season:** {player['Season']}")

    st.markdown("### Statistics Source")

    source = player["Stats_Source"]

    if pd.notna(source):
        st.caption(str(source))
    else:
        st.caption("No source information provided in the CSV.")


# ==========================================
# SKATER LEADERS
# ==========================================

elif page == "Skater Leaders":

    st.markdown(
        '<div class="section-title">SKATER LEADERBOARD</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Compare Virginia Tech forwards and defensemen "
        "using their available season statistics."
    )

    if skaters.empty:
        st.warning("No skater statistics were found in the CSV.")
        st.stop()

    stat_choice = st.selectbox(
        "Rank players by",
        [
            "Points",
            "Goals",
            "Assists",
            "Points_Per_Game",
            "Penalty_Minutes"
        ]
    )

    ranked = skaters.dropna(
        subset=[stat_choice]
    ).sort_values(
        stat_choice,
        ascending=False
    )

    if ranked.empty:
        st.info("No published values are available for this statistic.")
    else:

        display = ranked[
            [
                "Jersey_Number",
                "Player",
                "Position_Display",
                "GP",
                "Goals",
                "Assists",
                "Points",
                "Points_Per_Game",
                "Penalty_Minutes"
            ]
        ].copy()

        display = display.rename(columns={
            "Jersey_Number": "#",
            "Position_Display": "Position",
            "Points_Per_Game": "Points / Game",
            "Penalty_Minutes": "PIM"
        })

        st.dataframe(
            display,
            use_container_width=True,
            hide_index=True
        )

        chart = px.bar(
            ranked.head(10),
            x=stat_choice,
            y="Player",
            orientation="h",
            title=f"Top 10 Players: {stat_choice.replace('_', ' ')}",
            color_discrete_sequence=[MAROON]
        )

        chart.update_layout(
            paper_bgcolor=NAVY,
            plot_bgcolor=NAVY,
            font_color=WHITE,
            yaxis={"categoryorder": "total ascending"}
        )

        st.plotly_chart(chart, use_container_width=True)

    st.download_button(
        "Download Skater Statistics",
        data=skaters.to_csv(index=False).encode("utf-8"),
        file_name="vt_skater_statistics.csv",
        mime="text/csv"
    )


# ==========================================
# GOALIE LEADERS
# ==========================================

elif page == "Goalie Leaders":

    st.markdown(
        '<div class="section-title">GOALTENDER STATISTICS</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Explore individual Virginia Tech goalie performance."
    )

    if goalies.empty:
        st.warning("No goalie records were found in the CSV.")
        st.stop()

    goalie_display = goalies[
        [
            "Jersey_Number",
            "Player",
            "GP",
            "Wins",
            "Losses",
            "GAA",
            "Save_Percentage",
            "Saves",
            "Goals_Against",
            "Shutouts"
        ]
    ].copy()

    goalie_display = goalie_display.rename(columns={
        "Jersey_Number": "#",
        "Save_Percentage": "Save %",
        "Goals_Against": "Goals Against",
        "Shutouts": "Shutouts"
    })

    st.dataframe(
        goalie_display,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("### Goalie Comparison")

    goalie_stat = st.selectbox(
        "Compare goalies by",
        ["Save_Percentage", "GAA", "Wins", "Saves", "Shutouts"]
    )

    goalie_ranked = goalies.dropna(
        subset=[goalie_stat]
    ).copy()

    # Higher is better for save percentage, wins, saves and shutouts.
    # Lower is better for goals-against average.
    goalie_ranked = goalie_ranked.sort_values(
        goalie_stat,
        ascending=(goalie_stat == "GAA")
    )

    if not goalie_ranked.empty:

        chart = px.bar(
            goalie_ranked,
            x="Player",
            y=goalie_stat,
            title=f"Goalie Comparison: {goalie_stat.replace('_', ' ')}",
            color_discrete_sequence=[MAROON]
        )

        chart.update_layout(
            paper_bgcolor=NAVY,
            plot_bgcolor=NAVY,
            font_color=WHITE
        )

        st.plotly_chart(chart, use_container_width=True)

    st.download_button(
        "Download Goalie Statistics",
        data=goalies.to_csv(index=False).encode("utf-8"),
        file_name="vt_goalie_statistics.csv",
        mime="text/csv"
    )


# ==========================================
# TEAM OVERVIEW
# ==========================================

elif page == "Team Overview":
    st.markdown('<div class="section-title">VIRGINIA TECH TEAM OVERVIEW</div>', unsafe_allow_html=True)
    played, wins, losses, ties, gf, ga = team_summary()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Record", f"{wins}-{losses}-{ties}")
    c2.metric("Goals For", gf)
    c3.metric("Goals Against", ga)
    c4.metric("Goal Differential", gf - ga)

    st.markdown("### Standout Statistics")
    st.write("- " + leader_text("Points", "points"))
    st.write("- " + leader_text("Goals", "goals"))
    st.write("- " + leader_text("Assists", "assists"))
    if not goalies.empty:
        goalie_valid = goalies.dropna(subset=["Save_Percentage"]).sort_values("Save_Percentage", ascending=False)
        if not goalie_valid.empty:
            g = goalie_valid.iloc[0]
            st.write(f"- {g['Player']} leads the available goalie statistics with a {g['Save_Percentage'] * 100:.1f}% save percentage.")

    st.markdown("### Key Things for Team Success")
    priorities = []
    if gf <= ga: priorities.append("Create more quality scoring chances and improve finishing because the team is at or below break-even in goal differential.")
    else: priorities.append("Continue converting offensive opportunities while protecting the current positive goal differential.")
    if not goalies.empty and goalies["Save_Percentage"].notna().any():
        priorities.append("Keep pressure off the goalie by limiting high-danger chances and maintaining defensive structure.")
    priorities.extend(["Start games with disciplined puck management and strong special-teams execution.",
                       "Use the team's leading scorers in high-leverage situations while creating secondary scoring."])
    for item in priorities:
        st.write(f"- {item}")

    if not played.empty:
        st.markdown("### Recent Results")
        st.dataframe(played[["VT vs Opponent", "Score", "Result"]].tail(5), use_container_width=True, hide_index=True)

# ==========================================
# NEXT GAME PREVIEW
# ==========================================

elif page == "Next Game Preview":
    st.markdown('<div class="section-title">NEXT GAME PREVIEW</div>', unsafe_allow_html=True)
    upcoming = schedule[~schedule["Played"]].copy()
    if upcoming.empty:
        st.warning("No upcoming game was found. Upload a schedule containing future games marked 'Not played'.")
    else:
        game = upcoming.iloc[0]
        opponent = game["Opponent"]
        played, wins, losses, ties, gf, ga = team_summary()
        st.subheader(f"Virginia Tech vs {opponent}")
        c1, c2, c3 = st.columns(3)
        c1.metric("Current Record", f"{wins}-{losses}-{ties}")
        c2.metric("Goals Per Played Game", f"{gf / len(played):.2f}" if len(played) else "—")
        c3.metric("Goal Differential", gf - ga)
        st.markdown("### Players to Watch")
        leaders = skaters.dropna(subset=["Points"]).sort_values("Points", ascending=False).head(3)
        if leaders.empty:
            st.write("No skater point totals are available.")
        else:
            for _, row in leaders.iterrows():
                st.write(f"- **{row['Player']}** — {row['Goals']:.0f} goals, {row['Assists']:.0f} assists, {row['Points']:.0f} points.")
        st.markdown("### Preview Storylines")
        st.write(f"- Virginia Tech enters the matchup with a {wins}-{losses}-{ties} record in the uploaded schedule.")
        st.write(f"- The team has scored {gf} goals and allowed {ga}.")
        st.write(f"- The main reporting question is how Virginia Tech will create offense and control the game against {opponent}.")
        st.markdown("### Interview Questions")
        questions = [
            f"What is the biggest challenge {opponent} presents in the next game?",
            "What did the team learn from its most recent game that can carry over?",
            "How can the team create more quality scoring chances?",
            "Which part of the game plan will be most important early?",
            "What do you personally want to execute better in this matchup?",
            "How will the team respond if the game becomes close late?"
        ]
        for q in questions:
            st.write(f"- {q}")
        st.download_button("Download Next-Game Questions", "\n".join(f"- {q}" for q in questions), "vt_next_game_interview_questions.txt")

# ==========================================
# REPORTER TOOLKIT
# ==========================================

elif page == "Reporter Toolkit":
    st.markdown('<div class="section-title">REPORTER TOOLKIT</div>', unsafe_allow_html=True)
    st.write("Use the uploaded player database and schedule to prepare coverage.")

    tab1, tab2, tab3, tab4 = st.tabs(["Game Analysis", "Storylines", "Interviews", "Recap & Fact-Check"])

    with tab1:
        played, wins, losses, ties, gf, ga = team_summary()
        st.subheader("Game-Statistics Analysis")
        st.write(f"Record: **{wins}-{losses}-{ties}** | Goals: **{gf} for, {ga} against**")
        if not played.empty:
            analysis = played[["VT vs Opponent", "Score", "Result"]].copy()
            st.dataframe(analysis, use_container_width=True, hide_index=True)
        st.write("- " + leader_text("Points", "points"))
        st.write("- " + leader_text("Goals", "goals"))
        st.write("- " + leader_text("Assists", "assists"))

    with tab2:
        st.subheader("Interesting Storylines")
        storylines = [
            leader_text("Points", "points"),
            leader_text("Goals", "goals"),
            leader_text("Assists", "assists"),
            "Compare the team's offensive production with its defensive results and goal differential.",
            "Look for recent momentum, close games, and whether secondary scorers are contributing."
        ]
        for item in storylines:
            st.write(f"- {item}")

    with tab3:
        st.subheader("Interview Question Generator")
        target = st.radio("Questions for", ["Players", "Team/Coach"], horizontal=True)
        upcoming = schedule[~schedule["Played"]].copy()
        next_opponent = upcoming.iloc[0]["Opponent"] if not schedule.empty and not schedule[~schedule["Played"]].empty else "the next opponent"
        if target == "Players":
            questions = [
                f"What stands out to you about {next_opponent}?",
                "What part of your game do you want to improve in the next matchup?",
                "How can you help the team create more scoring chances?",
                "What has the team learned from its recent results?",
                "What will successful execution look like in the first period?"
            ]
        else:
            questions = [
                f"What is the team's plan for handling {next_opponent}?",
                "What statistical area needs the most improvement?",
                "How will the team create offense while limiting defensive mistakes?",
                "Which players or line combinations could be important?",
                "What would make this next game a successful performance?"
            ]
        for q in questions:
            st.write(f"- {q}")
        st.download_button("Download Interview Questions", "\n".join(f"- {q}" for q in questions), "vt_interview_questions.txt")

    with tab4:
        st.subheader("Postgame Recap / Broadcast Script")
        opponent = st.text_input("Opponent", "Opponent")
        vt_score = st.number_input("Virginia Tech score", min_value=0, step=1)
        opp_score = st.number_input("Opponent score", min_value=0, step=1)
        notes = st.text_area("Game notes or quotes", "")
        result = "won" if vt_score > opp_score else ("lost" if vt_score < opp_score else "tied")
        recap = f"Virginia Tech {result} {opponent}, {vt_score}-{opp_score}. "
        recap += f"The result puts the focus on the team's scoring and defensive execution. {notes}"
        st.text_area("Draft", recap, height=150)
        st.download_button("Download Recap", recap, "vt_postgame_recap.txt")
        st.markdown("### Fact-Check a Player Claim")
        claim_player = st.selectbox("Player", sorted(df["Player"].unique()), key="fact_player")
        claim_stat = st.selectbox("Statistic", ["Goals", "Assists", "Points", "GP"], key="fact_stat")
        claim_value = st.number_input("Claimed value", min_value=0.0, step=1.0, key="fact_value")
        actual = df.loc[df["Player"] == claim_player, claim_stat].iloc[0]
        if pd.isna(actual):
            st.warning("This statistic is not available in the uploaded CSV.")
        elif float(actual) == float(claim_value):
            st.success(f"Verified: {claim_player} has {actual:.0f} {claim_stat.lower()}.")
        else:
            st.error(f"Not verified: the uploaded CSV lists {actual:.0f} {claim_stat.lower()}.")

# ==========================================
# ABOUT THE DATA
# ==========================================

elif page == "About the Data":

    st.markdown(
        '<div class="section-title">ABOUT THE PLAYER DATABASE</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Sideline Sync organizes Virginia Tech hockey player "
        "statistics into an individual player database."
    )

    st.markdown("### Skater Statistics")

    st.write("""
    - GP: Games Played
    - Goals: Goals scored
    - Assists: Assists recorded
    - Points: Goals plus assists
    - Points Per Game: Average points per game
    - PIM: Penalty minutes
    """)

    st.markdown("### Goalie Statistics")

    st.write("""
    - GP: Games Played
    - GAA: Goals Against Average
    - Save Percentage: Percentage of shots saved
    - Wins and Losses
    - Saves
    - Goals Against
    - Shutouts
    """)

    st.markdown("### Understanding Missing Statistics")

    st.info(
        "A dash (—) means the CSV does not contain a published "
        "value for that statistic. It does not mean the player "
        "recorded zero."
    )

    st.markdown("### Current Dataset")

    st.metric("Players in CSV", len(df))

    st.caption(
        "Statistics reflect the data contained in the uploaded CSV. "
        "The app does not automatically retrieve updated season statistics."
    )

    st.markdown("### Data Sources")

    st.markdown(
        "- [Virginia Tech Hockey Statistics](https://virginiatechicehockey.com/stats.html)\n"
        "- [Virginia Tech Hockey Roster](https://virginiatechicehockey.com/roster.html)\n"
        "- [Elite Prospects](https://www.eliteprospects.com/team/10726/virginia-tech/stats?nation=USA)"
    )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "SIDELINE SYNC | VIRGINIA TECH HOCKEY | PLAYER ANALYTICS"
)