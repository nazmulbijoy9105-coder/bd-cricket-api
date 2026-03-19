"""
api/endpoints/national.py
All Bangladesh national team API endpoints.
Private — API key required for all routes.
"""

from fastapi import APIRouter, HTTPException, Query, Depends
from ..database import query_db, query_one
from ..dependencies import starter_required, pro_required, enterprise_required, get_current_user

router = APIRouter(prefix="/bd", tags=["Bangladesh Cricket"])


# ══════════════════════════════════════════════════════════════
# TEAM OVERVIEW
# ══════════════════════════════════════════════════════════════

@router.get("/overview")
def team_overview(current_user=starter_required):
    """Bangladesh national team all-time numeric summary across all formats."""
    stats = query_db("SELECT f.code, f.name, ts.* FROM team_format_stats ts JOIN formats f ON ts.format_id=f.format_id WHERE ts.year IS NULL")
    records = query_db("""
        SELECT r.*, p.name as player_name, f.code as format
        FROM records r
        JOIN formats f ON r.format_id=f.format_id
        LEFT JOIN players p ON r.player_id=p.player_id
        ORDER BY r.format_id, r.category
    """)
    return {"formats_summary": stats, "key_records": records}


@router.get("/stats/{format_code}")
def format_stats(format_code: str, year: int = None, current_user=starter_required):
    """Team stats for a specific format (TEST/ODI/T20I), optionally by year."""
    fmt = query_one("SELECT * FROM formats WHERE code=?", (format_code.upper(),))
    if not fmt:
        raise HTTPException(status_code=404, detail=f"Format '{format_code}' not found. Use TEST, ODI or T20I.")
    if year:
        stats = query_one("SELECT * FROM team_format_stats WHERE format_id=? AND year=?", (fmt["format_id"], year))
    else:
        stats = query_one("SELECT * FROM team_format_stats WHERE format_id=? AND year IS NULL", (fmt["format_id"],))
    if not stats:
        raise HTTPException(status_code=404, detail="No stats for this format/year.")
    return {"format": fmt["code"], "year": year or "all-time", "stats": stats}


# ══════════════════════════════════════════════════════════════
# PLAYERS
# ══════════════════════════════════════════════════════════════

@router.get("/players")
def list_players(
    role:        str  = Query(None, description="Batsman|Bowler|All-Rounder|Wicket-Keeper"),
    active_only: bool = Query(False),
    format_code: str  = Query(None, description="TEST|ODI|T20I"),
    skip:        int  = 0,
    limit:       int  = 50,
    current_user=starter_required
):
    """All Bangladesh national players with career numeric stats."""
    clauses, params = ["1=1"], []
    if role:
        clauses.append("role=?"); params.append(role)
    if active_only:
        clauses.append("is_active=1")
    if format_code:
        col = format_code.lower() + "_matches"
        clauses.append(f"{col}>0")
    where = " AND ".join(clauses)
    rows = query_db(
        f"""SELECT player_id, name, role, batting_style, bowling_style,
                   debut_format, debut_year, last_played_year, is_active,
                   test_matches, test_runs, test_wickets, test_bat_avg,
                   odi_matches, odi_runs, odi_wickets, odi_bat_avg, odi_strike_rate,
                   t20i_matches, t20i_runs, t20i_wickets, t20i_bat_avg, t20i_strike_rate
            FROM players WHERE {where}
            ORDER BY odi_matches DESC LIMIT ? OFFSET ?""",
        tuple(params) + (limit, skip)
    )
    return {"count": len(rows), "players": rows}


@router.get("/players/{player_id}")
def get_player(player_id: int, current_user=starter_required):
    """Full career numeric stats for one player across all formats."""
    p = query_one("SELECT * FROM players WHERE player_id=?", (player_id,))
    if not p:
        raise HTTPException(status_code=404, detail="Player not found.")
    return p


@router.get("/players/{player_id}/performances")
def player_performances(
    player_id:   int,
    format_code: str = Query(None),
    vs:          str = Query(None, description="Opponent abbreviation e.g. IND"),
    year:        int = Query(None),
    limit:       int = 20,
    current_user=starter_required
):
    """Per-match numeric performances for a player."""
    clauses = ["pf.player_id=?"]
    params  = [player_id]
    if format_code:
        clauses.append("f.code=?"); params.append(format_code.upper())
    if vs:
        clauses.append("c.abbreviation=?"); params.append(vs.upper())
    if year:
        clauses.append("strftime('%Y',m.date)=?"); params.append(str(year))
    where = " AND ".join(clauses)
    rows = query_db(
        f"""SELECT pf.innings_number, pf.runs_scored, pf.balls_faced,
                   pf.fours, pf.sixes, pf.strike_rate, pf.not_out,
                   pf.overs_bowled, pf.wickets_taken, pf.runs_conceded, pf.economy_rate,
                   pf.catches_taken, pf.stumpings,
                   pf.is_fifty, pf.is_century, pf.is_five_wkts,
                   m.date, m.result, f.code as format, c.name as opponent, v.name as venue
            FROM performances pf
            JOIN matches m  ON pf.match_id  = m.match_id
            JOIN formats f  ON m.format_id  = f.format_id
            JOIN countries c ON m.opponent_id = c.country_id
            LEFT JOIN venues v ON m.venue_id = v.venue_id
            WHERE {where}
            ORDER BY m.date DESC LIMIT ?""",
        tuple(params) + (limit,)
    )
    return {"player_id": player_id, "count": len(rows), "performances": rows}


@router.get("/players/{player_id}/vs/{opponent_abbr}")
def player_vs_opponent(player_id: int, opponent_abbr: str, format_code: str = None, current_user=starter_required):
    """Numeric stats for a player specifically against one opponent."""
    country = query_one("SELECT * FROM countries WHERE abbreviation=?", (opponent_abbr.upper(),))
    if not country:
        raise HTTPException(status_code=404, detail="Opponent not found.")
    clauses = ["pf.player_id=?", "m.opponent_id=?"]
    params  = [player_id, country["country_id"]]
    if format_code:
        clauses.append("f.code=?"); params.append(format_code.upper())
    where = " AND ".join(clauses)
    rows = query_db(
        f"""SELECT
               COUNT(*) as innings,
               SUM(pf.runs_scored) as runs,
               MAX(pf.runs_scored) as highest,
               ROUND(AVG(CASE WHEN pf.runs_scored IS NOT NULL THEN pf.runs_scored END),2) as avg,
               SUM(pf.fours) as fours,
               SUM(pf.sixes) as sixes,
               SUM(pf.wickets_taken) as wickets,
               ROUND(AVG(pf.economy_rate),2) as economy,
               SUM(pf.is_fifty) as fifties,
               SUM(pf.is_century) as centuries,
               f.code as format
            FROM performances pf
            JOIN matches m ON pf.match_id=m.match_id
            JOIN formats f ON m.format_id=f.format_id
            WHERE {where}
            GROUP BY f.code""",
        tuple(params)
    )
    return {"player_id": player_id, "vs": opponent_abbr.upper(), "stats": rows}


# ══════════════════════════════════════════════════════════════
# MATCHES
# ══════════════════════════════════════════════════════════════

@router.get("/matches")
def list_matches(
    format_code: str  = Query(None),
    vs:          str  = Query(None),
    result:      str  = Query(None, description="won|lost|draw|tie|no_result"),
    year:        int  = Query(None),
    is_world_cup:bool = Query(None),
    skip:        int  = 0,
    limit:       int  = 20,
    current_user=starter_required
):
    """Match results with numeric scorecards."""
    clauses, params = ["1=1"], []
    if format_code:
        clauses.append("f.code=?"); params.append(format_code.upper())
    if vs:
        clauses.append("c.abbreviation=?"); params.append(vs.upper())
    if result:
        clauses.append("m.result=?"); params.append(result.lower())
    if year:
        clauses.append("strftime('%Y',m.date)=?"); params.append(str(year))
    if is_world_cup is not None:
        clauses.append("m.is_world_cup=?"); params.append(1 if is_world_cup else 0)
    where = " AND ".join(clauses)
    rows = query_db(
        f"""SELECT m.match_id, f.code as format, m.series_name, m.date, m.result,
                   m.win_margin, m.win_type, c.name as opponent, c.abbreviation,
                   v.name as venue, v.city, m.is_home, m.tournament,
                   m.ban_innings1_runs, m.ban_innings1_wkts, m.ban_innings1_overs,
                   m.ban_innings2_runs, m.ban_innings2_wkts,
                   m.opp_innings1_runs, m.opp_innings1_wkts, m.opp_innings1_overs,
                   m.opp_innings2_runs, m.opp_innings2_wkts
            FROM matches m
            JOIN formats   f  ON m.format_id   = f.format_id
            JOIN countries c  ON m.opponent_id  = c.country_id
            LEFT JOIN venues v ON m.venue_id    = v.venue_id
            WHERE {where}
            ORDER BY m.date DESC LIMIT ? OFFSET ?""",
        tuple(params) + (limit, skip)
    )
    return {"count": len(rows), "matches": rows}


@router.get("/matches/{match_id}")
def get_match(match_id: int, current_user=starter_required):
    """Full numeric scorecard for one match."""
    m = query_one("""
        SELECT m.*, f.code as format, f.name as format_name,
               c.name as opponent_name, c.abbreviation as opponent_abbr,
               v.name as venue_name, v.city
        FROM matches m
        JOIN formats f ON m.format_id=f.format_id
        JOIN countries c ON m.opponent_id=c.country_id
        LEFT JOIN venues v ON m.venue_id=v.venue_id
        WHERE m.match_id=?
    """, (match_id,))
    if not m:
        raise HTTPException(status_code=404, detail="Match not found.")
    perfs = query_db("""
        SELECT pf.*, p.name, p.role
        FROM performances pf
        JOIN players p ON pf.player_id=p.player_id
        WHERE pf.match_id=?
        ORDER BY pf.innings_number, pf.batting_position
    """, (match_id,))
    return {"match": m, "performances": perfs}


# ══════════════════════════════════════════════════════════════
# SERIES & TOURNAMENTS
# ══════════════════════════════════════════════════════════════

@router.get("/series")
def list_series(format_code: str = None, year: int = None, current_user=starter_required):
    clauses, params = ["1=1"], []
    if format_code:
        clauses.append("f.code=?"); params.append(format_code.upper())
    if year:
        clauses.append("s.year=?"); params.append(year)
    where = " AND ".join(clauses)
    return query_db(
        f"SELECT s.*, f.code as format FROM series s JOIN formats f ON s.format_id=f.format_id WHERE {where} ORDER BY s.year DESC",
        tuple(params)
    )


@router.get("/tournaments")
def tournaments(format_code: str = None, current_user=starter_required):
    clauses, params = ["1=1"], []
    if format_code:
        clauses.append("f.code=?"); params.append(format_code.upper())
    where = " AND ".join(clauses)
    return query_db(
        f"SELECT tr.*, f.code as format FROM tournament_results tr JOIN formats f ON tr.format_id=f.format_id WHERE {where} ORDER BY tr.year DESC",
        tuple(params)
    )


# ══════════════════════════════════════════════════════════════
# RECORDS & LEADERBOARDS
# ══════════════════════════════════════════════════════════════

@router.get("/records")
def get_records(format_code: str = None, category: str = None, current_user=starter_required):
    clauses, params = ["1=1"], []
    if format_code:
        clauses.append("f.code=?"); params.append(format_code.upper())
    if category:
        clauses.append("r.category=?"); params.append(category.lower())
    where = " AND ".join(clauses)
    return query_db(
        f"""SELECT r.*, p.name as player_name, f.code as format
            FROM records r
            JOIN formats f ON r.format_id=f.format_id
            LEFT JOIN players p ON r.player_id=p.player_id
            WHERE {where} ORDER BY r.format_id, r.category""",
        tuple(params)
    )


@router.get("/leaderboard/batting")
def batting_leaderboard(format_code: str = Query(..., description="TEST|ODI|T20I"), limit: int = 20, current_user=starter_required):
    """Top Bangladesh batsmen by runs in a given format."""
    views = {"TEST": "v_test_batting_leaders", "ODI": "v_odi_batting_leaders", "T20I": "v_t20i_batting_leaders"}
    view = views.get(format_code.upper())
    if not view:
        raise HTTPException(status_code=400, detail="Use TEST, ODI or T20I.")
    return query_db(f"SELECT * FROM {view} LIMIT ?", (limit,))


@router.get("/leaderboard/bowling")
def bowling_leaderboard(format_code: str = Query(None), limit: int = 20, current_user=starter_required):
    """Top Bangladesh bowlers."""
    if format_code:
        col = format_code.lower() + "_wickets"
        return query_db(
            f"SELECT player_id, name, {col} as wickets FROM players WHERE {col}>0 ORDER BY {col} DESC LIMIT ?",
            (limit,)
        )
    return query_db("SELECT * FROM v_bowling_leaders LIMIT ?", (limit,))


# ══════════════════════════════════════════════════════════════
# HEAD-TO-HEAD
# ══════════════════════════════════════════════════════════════

@router.get("/h2h")
def head_to_head(
    vs:          str  = Query(None, description="Opponent abbreviation e.g. IND"),
    format_code: str  = Query(None),
    current_user=starter_required
):
    """Bangladesh win/loss record vs all opponents, or vs one."""
    clauses, params = ["1=1"], []
    if vs:
        c = query_one("SELECT country_id FROM countries WHERE abbreviation=?", (vs.upper(),))
        if c:
            clauses.append("h.opponent_id=?"); params.append(c["country_id"])
    if format_code:
        clauses.append("f.code=?"); params.append(format_code.upper())
    where = " AND ".join(clauses)
    return query_db(
        f"""SELECT h.*, c.name as opponent_name, c.abbreviation, f.code as format,
                   ROUND(CAST(h.ban_wins AS FLOAT)/NULLIF(h.matches,0)*100,1) as win_pct
            FROM head_to_head h
            JOIN countries c ON h.opponent_id=c.country_id
            JOIN formats   f ON h.format_id=f.format_id
            WHERE {where} ORDER BY h.matches DESC""",
        tuple(params)
    )


# ══════════════════════════════════════════════════════════════
# RANKINGS HISTORY (Pro tier)
# ══════════════════════════════════════════════════════════════

@router.get("/rankings")
def rankings(
    format_code: str  = Query(...),
    type_:       str  = Query("team", alias="type", description="team|batting|bowling|allrounder"),
    year:        int  = Query(None),
    current_user=pro_required
):
    """ICC numeric ranking history for Bangladesh team or individual players."""
    fmt = query_one("SELECT format_id FROM formats WHERE code=?", (format_code.upper(),))
    if not fmt:
        raise HTTPException(status_code=404, detail="Format not found.")
    clauses = ["r.format_id=?", "r.ranking_type=?"]
    params  = [fmt["format_id"], type_.lower()]
    if year:
        clauses.append("strftime('%Y',r.recorded_date)=?"); params.append(str(year))
    where = " AND ".join(clauses)
    return query_db(
        f"""SELECT r.*, p.name as player_name
            FROM rankings_history r
            LEFT JOIN players p ON r.player_id=p.player_id
            WHERE {where} ORDER BY r.recorded_date DESC LIMIT 100""",
        tuple(params)
    )


# ══════════════════════════════════════════════════════════════
# AI PREDICTIONS (Enterprise tier)
# ══════════════════════════════════════════════════════════════

@router.get("/predictions/{match_id}")
def match_prediction(match_id: int, current_user=enterprise_required):
    """AI win probability and top performer prediction. Enterprise only."""
    from ..ai.bd_predictions import predict_match
    match = query_one("SELECT * FROM matches WHERE match_id=?", (match_id,))
    if not match:
        raise HTTPException(status_code=404, detail="Match not found.")
    return predict_match(match_id, match)


@router.get("/venue-stats/{venue_id}")
def venue_stats(venue_id: int, format_code: str = None, current_user=pro_required):
    """Numeric stats at a specific venue."""
    v = query_one("SELECT * FROM venues WHERE venue_id=?", (venue_id,))
    if not v:
        raise HTTPException(status_code=404, detail="Venue not found.")
    clauses = ["m.venue_id=?"]
    params  = [venue_id]
    if format_code:
        clauses.append("f.code=?"); params.append(format_code.upper())
    where = " AND ".join(clauses)
    stats = query_one(
        f"""SELECT COUNT(*) as matches,
                   SUM(CASE WHEN m.result='won'  THEN 1 ELSE 0 END) as wins,
                   SUM(CASE WHEN m.result='lost' THEN 1 ELSE 0 END) as losses,
                   ROUND(AVG(m.ban_innings1_runs),0) as avg_ban_score,
                   ROUND(AVG(m.opp_innings1_runs),0) as avg_opp_score,
                   MAX(m.ban_innings1_runs) as highest_ban_score,
                   MAX(m.opp_innings1_runs) as highest_opp_score
            FROM matches m JOIN formats f ON m.format_id=f.format_id WHERE {where}""",
        tuple(params)
    )
    return {"venue": v, "stats": stats}
