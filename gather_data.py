"""Prepare the model's input files: read raw_data/, clean the files and write them to data/.

Combines the steps the NFL project did with scores/convert_team_names.py, gather_data.sh and manual edits.
The raw files are never changed, so this can be re-run at any time. The notebook runs it for you, or run:

    python3 gather_data.py

Raw files, added by hand (the NFL project had no download step):

    raw_data/yearly_plays/pbp-<year>.csv       play-by-play data
    raw_data/scores/<year>_scores.csv          date (MM/DD/YYYY), visitor, visitor score, home, home score
    raw_data/schedule/<year>_schedule.csv      date (YYYY-DD-MM), visitor, home (current season only)
"""
import csv
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
RAW_DIR = PROJECT_DIR / "raw_data"

TEAM_ABBREVIATIONS = {
    "Arizona Cardinals": "ARI",
    "Atlanta Falcons": "ATL",
    "Baltimore Ravens": "BAL",
    "Buffalo Bills": "BUF",
    "Carolina Panthers": "CAR",
    "Chicago Bears": "CHI",
    "Cincinnati Bengals": "CIN",
    "Cleveland Browns": "CLE",
    "Dallas Cowboys": "DAL",
    "Denver Broncos": "DEN",
    "Detroit Lions": "DET",
    "Green Bay Packers": "GB",
    "Houston Texans": "HOU",
    "Indianapolis Colts": "IND",
    "Jacksonville Jaguars": "JAX",
    "Kansas City Chiefs": "KC",
    "Las Vegas Raiders": "LV",
    "Los Angeles Chargers": "LAC",
    "Los Angeles Rams": "LA",
    "Miami Dolphins": "MIA",
    "Minnesota Vikings": "MIN",
    "New England Patriots": "NE",
    "New Orleans Saints": "NO",
    "New York Giants": "NYG",
    "New York Jets": "NYJ",
    "Philadelphia Eagles": "PHI",
    "Pittsburgh Steelers": "PIT",
    "San Francisco 49ers": "SF",
    "Seattle Seahawks": "SEA",
    "Tampa Bay Buccaneers": "TB",
    "Tennessee Titans": "TEN",
    "Washington Commanders": "WAS",
}

# Codes used in older play-by-play files, before the teams moved
OLD_TEAM_CODES = {"SD": "LAC", "OAK": "LV"}

# Play-by-play columns that hold a team code: OffenseTeam, DefenseTeam and PenaltyTeam
PLAY_TEAM_COLUMNS = (5, 6, 41)

SCORES_HEADER = ["Date (MM-DD-YYYY)", "Visitor", "Visitor Score", "Home", "Home Score"]
GAMES_HEADER = ["Date (YYYY-DD-MM)", "Visitor", "Home"]


def read_rows(path):
    """Return the non-empty rows of a CSV file."""
    with open(path, newline="") as file:
        return [row for row in csv.reader(file) if row]


def write_rows(path, rows):
    with open(path, "w", newline="") as file:
        csv.writer(file).writerows(rows)


def abbreviate(team, path):
    """Return a team's abbreviation, given its full name or abbreviation."""
    team = team.strip()
    if team in TEAM_ABBREVIATIONS.values():
        return team
    if team in TEAM_ABBREVIATIONS:
        return TEAM_ABBREVIATIONS[team]
    raise ValueError(f"Unknown team {team!r} in {path}")


def clean_scores(path):
    """Return score rows with team abbreviations, without any header or extra columns (such as OT)."""
    rows = read_rows(path)
    if rows[0][0].startswith("Date"):
        rows = rows[1:]
    return [
        [date, abbreviate(visitor, path), visitor_score, abbreviate(home, path), home_score]
        for date, visitor, visitor_score, home, home_score, *_ in rows
    ]


def clean_plays(path):
    """Return the play-by-play rows, header included, with old team codes replaced."""
    rows = read_rows(path)
    for play in rows[1:]:
        for column in PLAY_TEAM_COLUMNS:
            play[column] = OLD_TEAM_CODES.get(play[column], play[column])
    return rows


def find_upcoming_games(schedule_path, scores):
    """Return the scheduled games that don't have a score yet."""
    played = {(visitor, home) for _, visitor, _, home, _ in scores}
    games = [
        [date, abbreviate(visitor, schedule_path), abbreviate(home, schedule_path)]
        for date, visitor, home in read_rows(schedule_path)[1:]
    ]
    return [game for game in games if (game[1], game[2]) not in played]


def gather_data(data_dir, first_season, current_season):
    """Write the cleaned scores, plays and upcoming games to data_dir."""
    data_dir = Path(data_dir)
    data_dir.mkdir(parents=True, exist_ok=True)

    for season in range(first_season, current_season + 1):
        scores = clean_scores(RAW_DIR / "scores" / f"{season}_scores.csv")
        write_rows(data_dir / f"{season}_scores.csv", [SCORES_HEADER, *scores])
        write_rows(data_dir / f"pbp-{season}.csv", clean_plays(RAW_DIR / "yearly_plays" / f"pbp-{season}.csv"))

    # After the loop, scores holds the current season's scores.
    upcoming = find_upcoming_games(RAW_DIR / "schedule" / f"{current_season}_schedule.csv", scores)
    write_rows(data_dir / f"{current_season}_games_second_half.csv", [GAMES_HEADER, *upcoming])
    print(f"Prepared seasons {first_season}-{current_season}: {len(scores)} games played and "
          f"{len(upcoming)} to predict in {current_season}.")


if __name__ == "__main__":
    gather_data(PROJECT_DIR / "data", first_season=2014, current_season=2024)
