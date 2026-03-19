"""ai/bd_predictions.py — Bangladesh match prediction engine."""
from api.database import query_db, query_one

def predict_match(match_id:int, match:dict) -> dict:
    opp = query_one("SELECT * FROM countries WHERE country_id=?", (match.get("opponent_id"),)) or {}
    h2h = query_one("SELECT * FROM head_to_head WHERE format_id=? AND opponent_id=?",
                    (match.get("format_id"), match.get("opponent_id"))) or {}
    matches  = h2h.get("matches") or 1
    wins     = h2h.get("ban_wins") or 0
    win_prob = round(wins / matches, 3)
    top_scorer = (query_db("SELECT name,player_id,odi_runs,odi_bat_avg FROM players WHERE is_active=1 ORDER BY odi_runs DESC LIMIT 1") or [{}])[0]
    top_bowler = (query_db("SELECT name,player_id,odi_wickets,odi_economy FROM players WHERE is_active=1 AND odi_wickets>0 ORDER BY odi_wickets DESC LIMIT 1") or [{}])[0]
    return {
        "match_id":                   match_id,
        "opponent":                   opp.get("name"),
        "ban_win_probability":        win_prob,
        "predicted_top_scorer":       top_scorer,
        "predicted_top_wicket_taker": top_bowler,
        "h2h_context":                {"matches":matches,"ban_wins":wins,"ban_losses":h2h.get("ban_losses",0)},
        "model":                      "statistical_v1",
        "disclaimer":                 "AI estimate based on numeric historical data only.",
    }
