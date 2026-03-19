"""
scraper/scrape_national.py
Scrapes Bangladesh national team match data from ESPNcricinfo.
Numeric stats only — no commentary, no biography.
Usage:
  python -m scraper.scrape_national --format TEST --all
  python -m scraper.scrape_national --format ODI --year 2025
  python -m scraper.scrape_national --format T20I --latest
"""

import argparse
import time
import requests
from bs4 import BeautifulSoup
from .utils import fetch, safe_int, safe_float, parse_overs

# ESPNcricinfo Bangladesh player ID (series listing)
# Bangladesh = team ID 25
BD_TEAM_ID = 25

# Format to ESPNcricinfo class ID mapping
FORMAT_IDS = {
    "TEST": 1,
    "ODI":  2,
    "T20I": 3,
}

# Bangladesh series IDs by format (add new ones when announced)
# Get from: https://www.espncricinfo.com/team/bangladesh-25/series
SERIES_REGISTRY = {
    "TEST": {
        2000: 60693, 2001: 60997, 2002: 61227, 2003: 61569, 2004: 62215,
        2005: 63919, 2006: 65219, 2007: 311516, 2008: 313988, 2009: 375948,
        2010: 418578, 2011: 484468, 2012: 520843, 2013: 605773, 2014: 664358,
        2015: 731985, 2016: 984827, 2017: 1040542, 2018: 1111481, 2019: 1167175,
        2020: 1187015, 2021: 1230380, 2022: 1299544, 2023: 1355413, 2024: 1408990, 2025: 1450100,
    },
    "ODI": {
        2006: 63738, 2007: 295902, 2008: 326082, 2009: 382606, 2010: 418578,
        2011: 470893, 2012: 519784, 2013: 596368, 2014: 656938, 2015: 743144,
        2016: 984827, 2017: 1040542, 2018: 1111481, 2019: 1167175, 2020: 1187015,
        2021: 1230380, 2022: 1299544, 2023: 1355413, 2024: 1408990, 2025: 1450100,
    },
    "T20I": {
        2007: 295902, 2009: 375948, 2011: 484468, 2012: 520843, 2014: 656938,
        2016: 984827, 2017: 1040542, 2018: 1111481, 2019: 1167175, 2020: 1187015,
        2021: 1230380, 2022: 1299544, 2023: 1355413, 2024: 1408990, 2025: 1450100,
    },
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}


def scrape_player_stats(format_code: str = "ODI"):
    """
    Scrape Bangladesh player career stats for one format.
    Updates players table — numeric values only.
    """
    from api.database import execute_db, query_db

    fmt_id = FORMAT_IDS.get(format_code.upper(), 2)
    url = (f"https://stats.espncricinfo.com/ci/engine/records/batting/most_runs_career.html"
           f"?team={BD_TEAM_ID};type=team;id={fmt_id}")

    soup = fetch(url)
    if not soup:
        print(f"[scraper] Could not fetch batting stats for {format_code}")
        return

    prefix = format_code.lower()
    rows = soup.select("table.engineTable tr.data1, table.engineTable tr.data2")
    updated = 0
    for row in rows:
        cols = [td.get_text(strip=True) for td in row.select("td")]
        if len(cols) < 10:
            continue
        name    = cols[1].split(" (")[0].strip()
        matches = safe_int(cols[3])
        innings = safe_int(cols[4])
        no      = safe_int(cols[5])
        runs    = safe_int(cols[6])
        hs      = safe_int(cols[7].replace("*",""))
        avg     = safe_float(cols[8])
        sr      = safe_float(cols[10]) if format_code != "TEST" else 0.0
        cents   = safe_int(cols[11])
        fifties = safe_int(cols[12])
        fours   = safe_int(cols[14]) if len(cols) > 14 else 0
        sixes   = safe_int(cols[15]) if len(cols) > 15 else 0

        execute_db(
            f"""UPDATE players SET
                {prefix}_matches=?, {prefix}_innings_bat=?, {prefix}_not_outs=?,
                {prefix}_runs=?, {prefix}_hs=?, {prefix}_bat_avg=?,
                {prefix}_strike_rate=?, {prefix}_centuries=?, {prefix}_fifties=?,
                {prefix}_fours=?, {prefix}_sixes=?, updated_at=CURRENT_TIMESTAMP
                WHERE name=?""",
            (matches, innings, no, runs, hs, avg, sr, cents, fifties, fours, sixes, name),
        )
        updated += 1

    print(f"[scraper] {format_code} batting: updated {updated} players")


def scrape_bowling_stats(format_code: str = "ODI"):
    """Scrape Bangladesh bowling stats — numeric only."""
    from api.database import execute_db

    fmt_id = FORMAT_IDS.get(format_code.upper(), 2)
    url = (f"https://stats.espncricinfo.com/ci/engine/records/bowling/most_wickets_career.html"
           f"?team={BD_TEAM_ID};type=team;id={fmt_id}")

    soup = fetch(url)
    if not soup:
        return

    prefix = format_code.lower()
    rows   = soup.select("table.engineTable tr.data1, table.engineTable tr.data2")
    updated = 0
    for row in rows:
        cols = [td.get_text(strip=True) for td in row.select("td")]
        if len(cols) < 9:
            continue
        name    = cols[1].split(" (")[0].strip()
        matches = safe_int(cols[3])
        inns    = safe_int(cols[4])
        overs   = safe_float(cols[5])
        wkts    = safe_int(cols[6])
        runs_g  = safe_int(cols[7])
        econ    = safe_float(cols[8])
        avg_b   = safe_float(cols[9])  if len(cols) > 9  else 0.0
        sr_b    = safe_float(cols[10]) if len(cols) > 10 else 0.0
        bb      = cols[11]             if len(cols) > 11 else "0/0"
        five_w  = safe_int(cols[12])   if len(cols) > 12 else 0

        execute_db(
            f"""UPDATE players SET
                {prefix}_innings_bowl=?, {prefix}_overs=?, {prefix}_wickets=?,
                {prefix}_runs_given=?, {prefix}_economy=?, {prefix}_bowl_avg=?,
                {prefix}_sr_bowl=?, {prefix}_best_bowling=?, {prefix}_five_wkts=?,
                updated_at=CURRENT_TIMESTAMP WHERE name=?""",
            (inns, overs, wkts, runs_g, econ, avg_b, sr_b, bb, five_w, name),
        )
        updated += 1

    print(f"[scraper] {format_code} bowling: updated {updated} players")


def scrape_match_results(format_code: str, year: int = None, latest_only: bool = False):
    """
    Scrape match results for Bangladesh national team.
    Stores numeric scorecards only.
    """
    from api.database import execute_db, query_one

    series_map = SERIES_REGISTRY.get(format_code.upper(), {})
    years_to_scrape = [year] if year else sorted(series_map.keys(), reverse=True)
    if latest_only:
        years_to_scrape = [max(series_map.keys())]

    total = 0
    for yr in years_to_scrape:
        sid = series_map.get(yr)
        if not sid:
            continue
        url = f"https://www.espncricinfo.com/series/{sid}/match-schedule-fixtures-and-results"
        soup = fetch(url)
        if not soup:
            print(f"[scraper] Could not fetch {format_code} {yr}")
            continue

        links = soup.select("a[href*='/full-scorecard']")
        print(f"[scraper] {format_code} {yr}: {len(links)} matches found")

        for link in links:
            href  = link.get("href", "")
            parts = [p for p in href.split("/") if p.isdigit()]
            if not parts:
                continue
            match_id = int(parts[-1])
            if query_one("SELECT 1 FROM matches WHERE match_id=?", (match_id,)):
                continue

            score_soup = fetch(f"https://www.espncricinfo.com{href}")
            if score_soup:
                _store_scorecard(match_id, format_code, score_soup)
                total += 1

    print(f"[scraper] Total new matches stored: {total}")


def _store_scorecard(match_id: int, format_code: str, soup: BeautifulSoup):
    """Extract and store only numeric fields from scorecard."""
    from api.database import execute_db, query_one

    try:
        fmt = query_one("SELECT format_id FROM formats WHERE code=?", (format_code.upper(),))
        if not fmt:
            return

        date_el = soup.select_one(".match-info-link-LIVE, [class*='date'], .schedule-header")
        date_str = date_el.get_text(strip=True)[:10] if date_el else "2025-01-01"

        venue_el = soup.select_one("[class*='ground'], .info-icon + span")
        venue    = venue_el.get_text(strip=True)[:100] if venue_el else None

        # Find opponent
        team_els = soup.select(".cscore_name--long")
        opponent_abbr = None
        for t in team_els:
            txt = t.get_text(strip=True)
            if "Bangladesh" not in txt:
                opponent_abbr = txt[:3].upper()
                break

        opp = query_one("SELECT country_id FROM countries WHERE abbreviation=?", (opponent_abbr,)) if opponent_abbr else None

        # Parse innings totals (numeric only)
        innings = soup.select(".scorecard-section, [class*='innings']")
        scores  = []
        for inn in innings[:4]:
            total_el = inn.select_one(".total-score, [class*='total']")
            if total_el:
                txt   = total_el.get_text(strip=True)
                parts = txt.split()
                score = parts[0] if parts else "0/0"
                runs, wkts = (safe_int(x) for x in (score + "/10").split("/")[:2])
                overs = 0.0
                for p in parts:
                    if "ov" in p.lower():
                        overs = parse_overs(p.replace("ov","").replace("(","").strip())
                        break
                scores.append((runs, wkts, overs))

        while len(scores) < 4:
            scores.append((None, None, None))

        result_el = soup.select_one(".result-tag, [class*='result']")
        result    = "completed"
        if result_el:
            txt = result_el.get_text(strip=True).lower()
            if "won"       in txt: result = "won"
            elif "lost"    in txt: result = "lost"
            elif "draw"    in txt: result = "draw"
            elif "tie"     in txt: result = "tie"
            elif "abandon" in txt: result = "abandoned"
            elif "no result" in txt: result = "no_result"

        execute_db(
            """INSERT OR IGNORE INTO matches(
               match_id,format_id,date,opponent_id,
               ban_innings1_runs,ban_innings1_wkts,ban_innings1_overs,
               ban_innings2_runs,ban_innings2_wkts,ban_innings2_overs,
               opp_innings1_runs,opp_innings1_wkts,opp_innings1_overs,
               opp_innings2_runs,opp_innings2_wkts,opp_innings2_overs,
               result,status)
               VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,'completed')""",
            (match_id, fmt["format_id"], date_str,
             opp["country_id"] if opp else None,
             scores[0][0], scores[0][1], scores[0][2],
             scores[2][0], scores[2][1], scores[2][2],
             scores[1][0], scores[1][1], scores[1][2],
             scores[3][0], scores[3][1], scores[3][2],
             result),
        )
    except Exception as e:
        print(f"[scraper] Error on match {match_id}: {e}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Scrape Bangladesh national team data")
    parser.add_argument("--format",  required=True, choices=["TEST","ODI","T20I"], help="Format to scrape")
    parser.add_argument("--year",    type=int, help="Specific year")
    parser.add_argument("--all",     action="store_true", help="Scrape all years")
    parser.add_argument("--latest",  action="store_true", help="Latest season only")
    parser.add_argument("--players", action="store_true", help="Update player stats")
    args = parser.parse_args()

    if args.players:
        scrape_player_stats(args.format)
        scrape_bowling_stats(args.format)
    else:
        scrape_match_results(args.format, year=args.year, latest_only=args.latest)
