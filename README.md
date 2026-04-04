# MakerHub Challenge Board

A Flask web app where school clubs submit project ideas to compete for grants and supply packages, judged on upvotes and ROI score.

## Pages

| Route | Description |
|-------|-------------|
| `/` | Leaderboard — all entries ranked by upvotes |
| `/challenge` | Active challenge details, prize structure, top entries by ROI |
| `/submit` | Form to submit a new project idea |

## Quickstart (GitHub Codespaces or local)

```bash
pip install -r requirements.txt
python app.py
```

Then open `http://127.0.0.1:5000` in your browser.

Flask will auto-create `makerhub.db` (SQLite) on first run.

## ROI Score

`ROI = estimated_return / estimated_cost`

Higher scores rank better on the Challenge page. Upvotes also affect leaderboard position.

## Project structure

```
app.py            # Flask app — all routes, templates, and DB logic
requirements.txt  # Python dependencies
makerhub.db       # SQLite database (auto-created on first run)
```
