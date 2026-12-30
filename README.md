# NFL Prediction Model

Predicts whether the home team will win each NFL game, using team features built from play-by-play data and a
stacking model (logistic regression, decision tree, CatBoost, XGBoost and k-nearest neighbors).

| File | Purpose |
|---|---|
| `NFL Prediction Model.ipynb` | Builds the features, trains the model and writes the predictions |
| `gather_data.py` | Cleans the raw data files. The notebook runs it for you |

## Setup

1. Clone the repo to `~/Desktop/NFL-Prediction-Model`. To use another location, change `PROJECT_DIR` near the
   top of the notebook.
2. Install the packages (developed with Python 3.12):

   ```bash
   pip install jupyter pandas scikit-learn catboost xgboost
   ```

3. Add the data files described below.

## Data

The data isn't in this repo because of its size (about 100 MB). Create a `raw_data` folder laid out like this:

```
raw_data/
├── yearly_plays/   pbp-2014.csv ... pbp-2024.csv
├── scores/         2014_scores.csv ... 2024_scores.csv
└── schedule/       2024_schedule.csv
```

`gather_data.py` never changes these files. Cleaned copies and all results go in `data/`.

### Play-by-play: `pbp-<year>.csv`

One row per play, with exactly these 45 columns in this order. Some of the names are blank.

```
GameId,GameDate,Quarter,Minute,Second,OffenseTeam,DefenseTeam,Down,ToGo,YardLine,,SeriesFirstDown,,NextScore,Description,TeamWin,,,SeasonYear,Yards,Formation,PlayType,IsRush,IsPass,IsIncomplete,IsTouchdown,PassType,IsSack,IsChallenge,IsChallengeReversed,Challenger,IsMeasurement,IsInterception,IsFumble,IsPenalty,IsTwoPointConversion,IsTwoPointConversionSuccessful,RushDirection,YardLineFixed,YardLineDirection,IsPenaltyAccepted,PenaltyTeam,IsNoPlay,PenaltyType,PenaltyYards
```

`GameDate` is `YYYY-MM-DD`, and teams are abbreviations such as `KC`.

> **Note:** these files are believed to be from an earlier version of [NFLsavant](https://nflsavant.com/about).
> The site still offers files with the same names, but they are now much larger and built from nflfastR data, so
> expect to convert them to the columns above before using them here.

### Scores: `<year>_scores.csv`

One row per completed regular season game. Teams can be full names or abbreviations.

```
Date (MM-DD-YYYY),Visitor,Visitor Score,Home,Home Score
09/05/2024,BAL,20,KC,27
```

### Schedule: `2024_schedule.csv`

Every game of the current season. Note that the date is year-**day**-month.

```
Date (YYYY-DD-MM),Visitor,Home
2024-05-09,BAL,KC
```

## Making predictions

1. Add the latest results to `raw_data/scores/2024_scores.csv`.
2. Replace `raw_data/yearly_plays/pbp-2024.csv` with the latest plays.
3. In the notebook, set `USE_BEST_COMBINATION = True`. This takes a few minutes. `False` tries every feature
   combination, which takes hours, and saves the predictions of whichever combination ran last.
4. Run every section except the optional backtest.

The predictions are written to `data/probabilities_2024_second_half.csv`. They cover every scheduled game that
doesn't have a score yet.

## Accuracy

Measured with `USE_BEST_COMBINATION = True`. In each season, the model trains on the first half and predicts the
second half.

| Seasons | Games | Model | Always picking the home team |
|---|---|---|---|
| 2014-2022 | 1,168 | about 61% | 55.1% |
| 2024 (weeks 9-17) | 128 | 72.7% | 53.9% |

The 2024 result is a small sample, so the longer-run figure is the better guide. Results vary slightly between runs.

### Known limitations

- The best feature combination was chosen before a data-matching bug was fixed, so it may no longer be the best.
- In some 2014-2022 seasons, 2-5 of the test games are also in the training data. Leaving them out lowers the
  accuracy by about half a point.
- The play-by-play data used is missing some games from 2017-2019 and 2021-2023.
- The 2024 schedule used is missing five week 17 games and all of week 18.
