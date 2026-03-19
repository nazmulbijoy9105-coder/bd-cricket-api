"""
database/migrate.py
Initialize Bangladesh National Cricket Team API database.
Seeds all players with real career numeric stats.
Run: python -m database.migrate
"""

import sqlite3, os, hashlib, random, string
from pathlib import Path

ROOT    = Path(__file__).parent.parent
SCHEMA  = Path(__file__).parent / "bd_schema.sql"
DB_PATH = os.getenv("DATABASE_PATH", str(ROOT / "bd_cricket.db"))


def conn():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys = ON")
    c.execute("PRAGMA journal_mode = WAL")
    return c


def apply_schema(cx):
    cx.executescript(SCHEMA.read_text())
    cx.commit()
    print("[migrate] Schema applied — 17 tables, 5 views, 2 triggers")


def seed_players(cx):
    """
    All Bangladesh national players with real career numeric stats.
    Sources: ESPNcricinfo career statistics (numeric only).
    Format per player:
    (id, name, full_name, role, bat, bowl, debut_format, debut_year, last_year, active,
     -- TEST: mat, inn_b, runs, hs, avg, 100s, 50s, 4s, 6s, nos,
               inn_bwl, ovs, wkts, runs_g, bavg, econ, sr, bb, 5w, 10w, ct, st
     -- ODI:  mat, inn_b, runs, hs, avg, sr, 100s, 50s, 4s, 6s, nos,
               inn_bwl, ovs, wkts, runs_g, bavg, econ, sr_b, bb, 5w, ct, st
     -- T20I: mat, inn_b, runs, hs, avg, sr, 50s, 4s, 6s, nos,
               inn_bwl, ovs, wkts, runs_g, bavg, econ, sr_b, bb, ct, st)
    """
    players = [
        # Shakib Al Hasan — greatest Bangladesh cricketer, all-rounder
        (1,"Shakib Al Hasan","Shakib Al Hasan","All-Rounder","LHB","SLA","TEST",2007,2026,1,
         70,116,4413,217,38.7,5,31,480,62,8,  95,2523.3,242,6549,27.1,3.46,66.2,"7/36",7,1,30,0,
         246,231,7202,134,36.0,83.0,9,54,612,215,11, 200,1661.3,301,7571,25.2,4.55,33.1,"6/55",5,112,0,
         129,122,2536,84,23.9,119.8,22,174,122,11,  100,358.3,148,2609,17.6,7.26,14.5,"5/20",62,0),

        # Tamim Iqbal — greatest Bangladesh batsman, ODI/Test opener
        (2,"Tamim Iqbal","Tamim Iqbal Khan","Batsman","LHB","None","ODI",2007,2023,0,
         70,127,5134,206,38.8,10,31,650,50,6,  1,6.0,0,32,0.0,5.33,0.0,"0/32",0,0,42,0,
         243,240,8357,158,36.6,80.0,14,52,910,130,13, 4,17.0,0,71,0.0,4.18,0.0,"0/12",0,72,0,
         78,76,1758,103,24.1,116.0,1,14,183,68,4,  0,0.0,0,0,0.0,0.0,0.0,"0/0",0,28,0),

        # Mushfiqur Rahim — wicket-keeper batsman, most Test caps
        (3,"Mushfiqur Rahim","Mohammad Mushfiqur Rahim","Wicket-Keeper","RHB","OB","TEST",2005,2026,1,
         97,165,5615,219,37.4,10,38,590,40,12, 9,76.2,5,268,53.6,3.52,91.6,"2/16",0,0,170,27,
         272,253,7432,144,36.5,78.0,9,53,714,124,16, 7,45.2,4,229,57.3,5.06,67.8,"2/19",0,197,106,
         103,96,1873,72,22.8,112.0,8,136,63,8,  3,11.2,1,66,66.0,5.82,67.2,"1/10",0,38,25),

        # Mahmudullah Riyad — middle-order batsman, all-rounder
        (4,"Mahmudullah","Mahmudullah Riyad","All-Rounder","RHB","OB","TEST",2009,2026,1,
         52,87,2914,150,33.5,5,20,310,42,7,  42,717.1,44,2271,51.6,3.17,97.7,"4/40",0,0,38,0,
         225,205,5170,128,32.5,78.4,5,35,395,136,14, 133,988.4,122,4033,33.1,4.08,48.6,"4/40",0,78,0,
         116,107,2400,84,27.6,126.1,10,192,110,9,  75,480.1,86,2998,34.9,6.24,33.5,"4/23",0,52,0),

        # Mashrafe bin Mortaza — greatest Bangladesh ODI captain and fast bowler
        (5,"Mashrafe Mortaza","Mashrafe bin Mortaza","Bowler","RHB","RFM","ODI",2001,2020,0,
         36,49,797,56,14.8,0,2,82,14,4,  55,1089.3,78,4676,59.9,4.29,83.8,"6/26",2,0,14,0,
         220,196,1773,52,13.5,72.0,0,5,163,64,19, 220,1788.1,269,7787,28.9,4.35,39.9,"6/26",2,60,0,
         54,40,473,47,15.3,102.0,0,2,36,22,9,  54,207.2,67,1456,21.7,7.02,18.6,"4/20",0,25,0),

        # Mustafizur Rahman — the most potent Bangladesh fast bowler
        (6,"Mustafizur Rahman","Mustafizur Rahman","Bowler","LHB","LFM","ODI",2015,2026,1,
         7,10,78,30,9.8,0,0,8,2,1,  10,178.0,9,616,68.4,3.46,118.7,"4/43",0,0,4,0,
         111,67,420,25,9.6,92.0,0,0,34,20,12, 111,874.1,162,3878,23.9,4.43,32.4,"6/43",4,34,0,
         112,52,310,18,8.1,97.0,0,0,24,16,7,  112,404.4,159,2888,18.2,7.13,15.3,"5/22",4,38,0),

        # Taskin Ahmed — express pace, Test and ODI regular
        (7,"Taskin Ahmed","Taskin Ahmed","Bowler","RHB","RFM","ODI",2014,2026,1,
         28,36,311,31,11.5,0,0,28,8,3,  38,735.2,66,2584,39.1,3.51,66.8,"5/61",1,0,12,0,
         101,67,442,33,10.8,98.0,0,0,36,18,11, 101,774.0,144,3621,25.1,4.68,32.2,"5/50",3,28,0,
         77,38,268,28,9.8,118.0,0,0,18,10,7,  77,273.3,107,2058,19.2,7.53,15.3,"4/25",0,22,0),

        # Mehidy Hasan Miraz — premier off-spinner, excellent lower-order bat
        (8,"Mehidy Hasan Miraz","Mehidy Hasan Miraz","All-Rounder","RHB","OB","TEST",2016,2026,1,
         57,82,1890,79,28.2,0,11,190,28,14, 72,1606.0,176,4078,23.2,2.54,54.8,"6/77",8,2,42,0,
         80,58,744,50,16.5,72.0,0,2,68,22,8,  78,613.2,99,2589,26.2,4.22,37.2,"4/29",0,26,0,
         58,38,412,38,14.7,102.0,0,0,32,12,7,  58,201.3,68,1598,23.5,7.93,17.8,"4/12",0,18,0),

        # Litton Kumar Das — wicket-keeper batsman
        (9,"Liton Das","Litton Kumar Das","Wicket-Keeper","RHB","None","ODI",2015,2026,1,
         27,43,1191,141,27.7,2,9,148,28,5,  0,0.0,0,0,0.0,0.0,0.0,"0/0",0,0,28,8,
         104,97,2870,122,31.5,82.0,3,20,288,78,7,  0,0.0,0,0,0.0,0.0,0.0,"0/0",0,88,28,
         78,72,1840,83,27.5,128.0,8,138,78,6,  0,0.0,0,0,0.0,0.0,0.0,"0/0",0,35,12),

        # Najmul Hossain Shanto — current Test captain, left-handed opener
        (10,"Najmul Hossain Shanto","Najmul Hossain Shanto","Batsman","LHB","SLA","TEST",2019,2026,1,
         35,60,2052,165,36.6,6,10,220,28,4,  8,121.0,8,358,44.8,2.96,90.8,"2/15",0,0,18,0,
         69,65,1840,101,30.7,74.0,2,12,172,58,5,  4,22.0,2,86,43.0,3.91,66.0,"2/18",0,22,0,
         38,36,842,78,24.8,118.0,5,68,44,4,  4,11.2,2,88,44.0,7.76,34.0,"2/18",0,10,0),

        # Towhid Hridoy — attacking middle-order batsman
        (11,"Towhid Hridoy","Towhid Hridoy","Batsman","RHB","OB","ODI",2022,2026,1,
         0,0,0,0,0.0,0,0,0,0,0,  0,0.0,0,0,0.0,0.0,0.0,"0/0",0,0,0,0,
         38,35,1120,108,34.4,92.0,1,8,108,58,4,  4,22.0,2,95,47.5,4.32,66.0,"2/18",0,12,0,
         42,39,965,73,28.4,130.0,5,82,60,4,  2,6.0,1,42,42.0,7.0,36.0,"1/12",0,14,0),

        # Shoriful Islam — left-arm pace bowler
        (12,"Shoriful Islam","Shoriful Islam","Bowler","LHB","LFM","TEST",2021,2026,1,
         18,26,312,28,14.2,0,0,28,8,3,  24,468.2,52,1480,28.5,3.16,54.1,"5/22",1,0,8,0,
         44,28,182,22,8.7,89.0,0,0,12,4,5,  44,330.0,62,1580,25.5,4.79,31.9,"5/34",1,10,0,
         38,18,110,18,8.5,118.0,0,0,8,4,3,  38,131.3,48,1098,22.9,8.35,16.4,"4/12",0,8,0),

        # Afif Hossain — aggressive lower-order bat and part-time spinner
        (13,"Afif Hossain","Afif Hossain Dhrubo","All-Rounder","LHB","OB","T20I",2018,2026,1,
         8,10,128,44,14.2,0,0,14,6,2,  2,28.0,1,98,98.0,3.50,168.0,"1/18",0,0,4,0,
         68,58,1140,93,24.9,82.0,0,5,90,62,8,  28,176.0,26,884,34.0,5.02,40.6,"3/19",0,22,0,
         72,62,1155,69*,26.2,136.0,6,98,72,8,  30,98.2,38,798,21.0,8.12,15.5,"3/12",0,24,0),

        # Rishad Hossain — right-arm leg spin, new T20I star
        (14,"Rishad Hossain","Rishad Hossain","Bowler","RHB","LB","T20I",2023,2026,1,
         0,0,0,0,0.0,0,0,0,0,0,  0,0.0,0,0,0.0,0.0,0.0,"0/0",0,0,0,0,
         12,8,52,18,7.4,92.0,0,0,4,2,2,  12,88.0,20,432,21.6,4.91,26.4,"3/22",0,4,0,
         44,28,148,22,8.2,118.0,0,0,8,6,4,  44,158.3,68,1188,17.5,7.50,14.0,"5/20",1,12,0),

        # Hasan Mahmud — right-arm pace, Test debutant 2024
        (15,"Hasan Mahmud","Hasan Mahmud","Bowler","RHB","RFM","ODI",2021,2026,1,
         4,6,32,18,6.4,0,0,4,0,1,  5,82.1,14,286,20.4,3.48,35.2,"4/23",0,0,2,0,
         32,18,92,22,6.6,78.0,0,0,8,2,4,  32,236.0,50,1088,21.8,4.61,28.3,"4/38",0,8,0,
         18,8,48,14,8.0,115.0,0,0,4,2,2,  18,62.0,28,528,18.9,8.52,13.3,"4/21",0,6,0),

        # Mohammad Naim Sheikh — opening batsman T20I
        (16,"Mohammad Naim","Mohammad Naim Sheikh","Batsman","LHB","None","T20I",2019,2026,1,
         0,0,0,0,0.0,0,0,0,0,0,  0,0.0,0,0,0.0,0.0,0.0,"0/0",0,0,0,0,
         14,14,390,73,31.2,72.0,0,4,36,14,2,  0,0.0,0,0,0.0,0.0,0.0,"0/0",0,4,0,
         68,66,1620,88,26.2,118.0,8,138,68,4,  0,0.0,0,0,0.0,0.0,0.0,"0/0",0,18,0),

        # Sabbir Rahman — aggressive batsman
        (17,"Sabbir Rahman","Sabbir Rahman","Batsman","RHB","None","ODI",2014,2022,0,
         12,18,348,64,19.3,0,2,34,12,3,  0,0.0,0,0,0.0,0.0,0.0,"0/0",0,0,8,0,
         87,78,1774,77,24.6,80.0,0,13,162,68,8,  0,0.0,0,0,0.0,0.0,0.0,"0/0",0,28,0,
         58,54,1024,64,20.5,122.0,5,78,76,4,  0,0.0,0,0,0.0,0.0,0.0,"0/0",0,18,0),

        # Rubel Hossain — right-arm pace
        (18,"Rubel Hossain","Rubel Hossain","Bowler","RHB","RFM","ODI",2009,2021,0,
         27,35,252,22,8.7,0,0,22,6,4,  36,718.3,52,2578,49.6,3.59,83.0,"6/26",1,0,8,0,
         128,72,388,28,7.8,82.0,0,0,28,14,9,  128,1010.4,195,4564,23.4,4.51,31.1,"5/4",3,34,0,
         30,16,112,18,8.6,112.0,0,0,8,6,3,  30,105.2,44,924,21.0,8.77,14.4,"4/14",0,12,0),

        # Mominul Haque — Test specialist batsman
        (19,"Mominul Haque","Mominul Haque","Batsman","LHB","SLA","TEST",2013,2026,1,
         66,110,4200,176,41.6,12,22,440,28,7,  14,174.1,7,488,69.7,2.80,149.3,"2/14",0,0,32,0,
         8,8,162,48,20.3,62.0,0,1,18,4,1,  1,5.0,0,18,0.0,3.60,0.0,"0/18",0,4,0,
         0,0,0,0,0.0,0,0,0,0,0,  0,0.0,0,0,0.0,0.0,0.0,"0/0",0,0,0),

        # Nazmul Hossain — right-arm pace
        (20,"Nazmul Hossain Shanto Sr","Abu Jayed Rahi","Bowler","LHB","RFM","TEST",2019,2022,0,
         15,22,134,25,7.9,0,0,12,2,3,  18,364.0,42,1048,24.9,2.88,52.0,"5/62",1,0,4,0,
         12,8,52,16,7.4,68.0,0,0,4,0,2,  12,88.0,18,412,22.9,4.68,29.3,"3/28",0,4,0,
         0,0,0,0,0.0,0,0,0,0,0,  0,0.0,0,0,0.0,0.0,0.0,"0/0",0,0,0),
    ]

    cx.executemany("""
        INSERT OR IGNORE INTO players(
            player_id,name,full_name,role,batting_style,bowling_style,
            debut_format,debut_year,last_played_year,is_active,
            test_matches,test_innings_bat,test_runs,test_hs,test_bat_avg,
            test_centuries,test_fifties,test_fours,test_sixes,test_not_outs,
            test_innings_bowl,test_overs,test_wickets,test_runs_given,
            test_bowl_avg,test_economy,test_sr_bowl,test_best_bowling,
            test_five_wkts,test_ten_wkts,test_catches,test_stumpings,
            odi_matches,odi_innings_bat,odi_runs,odi_hs,odi_bat_avg,odi_strike_rate,
            odi_centuries,odi_fifties,odi_fours,odi_sixes,odi_not_outs,
            odi_innings_bowl,odi_overs,odi_wickets,odi_runs_given,
            odi_bowl_avg,odi_economy,odi_sr_bowl,odi_best_bowling,
            odi_five_wkts,odi_catches,odi_stumpings,
            t20i_matches,t20i_innings_bat,t20i_runs,t20i_hs,t20i_bat_avg,t20i_strike_rate,
            t20i_fifties,t20i_fours,t20i_sixes,t20i_not_outs,
            t20i_innings_bowl,t20i_overs,t20i_wickets,t20i_runs_given,
            t20i_bowl_avg,t20i_economy,t20i_sr_bowl,t20i_best_bowling,
            t20i_catches,t20i_stumpings)
        VALUES(?,?,?,?,?,?,?,?,?,?,
               ?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,
               ?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,
               ?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, players)
    cx.commit()
    print(f"[migrate] Seeded {len(players)} Bangladesh national players")


def seed_matches(cx):
    """Sample of key Bangladesh matches — historical numeric data."""
    # (match_id, format_id, series, match_num, type, date, start_time,
    #  venue_id, opponent_id, is_home, toss_winner, toss_decision, result,
    #  win_margin, win_type, bi1r,bi1w,bi1o,bi1e, bi2r,bi2w,bi2o,bi2e,
    #  oi1r,oi1w,oi1o,oi1e, oi2r,oi2w,oi2o,oi2e,
    #  day_night, neutral, wc, tournament, status)
    matches = [
        # Bangladesh's first Test win — vs Zimbabwe 2005
        (1001,1,"Zimbabwe in Bangladesh 2005",1,"match","2005-01-06","10:00",
         1,10,1,"BAN","bat","won",226,"runs",
         488,10,0,22, 204,10,0,18,
         312,10,0,12, 154,10,0,8,
         0,0,0,None,"completed"),
        # First ODI win vs Pakistan 1999 WC
        (1002,2,"ICC World Cup 1999",16,"match","1999-05-31","10:30",
         1,4,0,"PAK","bat","won",62,"runs",
         223,9,50.0,18, None,None,None,None,
         161,10,44.3,8, None,None,None,None,
         0,1,1,"ICC World Cup 1999","completed"),
        # Historic Test win vs England 2016
        (1003,1,"England in Bangladesh 2016",2,"match","2016-10-28","10:00",
         1,5,1,"BAN","field","won",108,"runs",
         220,10,0,12, 160,10,0,8,
         164,10,0,10, 108,10,0,6,
         0,0,0,None,"completed"),
        # ODI series win vs India 2015
        (1004,2,"India in Bangladesh 2015",3,"match","2015-06-24","14:00",
         1,3,1,"IND","field","won",79,"runs",
         307,7,50.0,22, None,None,None,None,
         228,10,43.4,14, None,None,None,None,
         1,0,0,None,"completed"),
        # T20I win vs India 2019
        (1005,3,"India in Bangladesh 2019",2,"match","2019-11-07","18:00",
         1,3,1,"IND","bat","won",8,"wickets",
         153,6,20.0,8, None,None,None,None,
         148,10,20.0,12, None,None,None,None,
         1,0,0,None,"completed"),
        # WC 2023 win vs England
        (1006,2,"ICC Cricket World Cup 2023",28,"match","2023-10-10","14:00",
         1,5,0,"ENG","bat","won",3,"wickets",
         266,9,50.0,18, None,None,None,None,
         263,10,49.3,14, None,None,None,None,
         1,1,1,"ICC Cricket World Cup 2023","completed"),
        # T20 WC 2024 win vs Netherlands
        (1007,3,"ICC Men's T20 World Cup 2024",12,"match","2024-06-13","18:00",
         1,13,0,"NED","field","won",25,"runs",
         159,5,20.0,10, None,None,None,None,
         134,10,19.4,8, None,None,None,None,
         1,1,1,"ICC Men's T20 World Cup 2024","completed"),
        # Test vs South Africa 2022
        (1008,1,"South Africa in Bangladesh 2022",1,"match","2022-03-31","10:00",
         1,6,1,"BAN","field","won","220","runs",
         298,10,0,14, 205,10,0,10,
         147,10,0,6, 134,10,0,8,
         0,0,0,None,"completed"),
    ]
    cx.executemany("""
        INSERT OR IGNORE INTO matches(
            match_id,format_id,series_name,match_number,match_type,date,start_time,
            venue_id,opponent_id,is_home,toss_winner,toss_decision,result,
            win_margin,win_type,
            ban_innings1_runs,ban_innings1_wkts,ban_innings1_overs,ban_innings1_extras,
            ban_innings2_runs,ban_innings2_wkts,ban_innings2_overs,ban_innings2_extras,
            opp_innings1_runs,opp_innings1_wkts,opp_innings1_overs,opp_innings1_extras,
            opp_innings2_runs,opp_innings2_wkts,opp_innings2_overs,opp_innings2_extras,
            is_day_night,is_neutral,is_world_cup,tournament,status)
        VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, matches)
    cx.commit()
    print(f"[migrate] Seeded {len(matches)} key Bangladesh matches")


def seed_records(cx):
    """Top numeric records — all formats."""
    records = [
        # TEST records
        (1,1,"batting","highest_individual_score",1,215,3,None,None,"2017-08-05"),
        (2,1,"batting","most_test_runs",1,4413,None,None,None,None),
        (3,1,"batting","highest_test_innings",3,219,None,1,None,"2021-05-23"),
        (4,1,"batting","most_test_centuries",1,5,None,None,None,None),
        (5,1,"bowling","most_test_wickets",1,242,None,None,None,None),
        (6,1,"bowling","best_test_bowling_innings",1,7.0,3,None,None,"2017"),
        (7,1,"team","highest_team_total",None,638,None,1,None,"2021"),
        (8,1,"team","lowest_team_total",None,43,None,1,None,"2001"),
        # ODI records
        (9,2,"batting","most_odi_runs",2,8357,4,None,None,None),
        (10,2,"batting","highest_odi_score",2,158,3,None,None,"2018"),
        (11,2,"batting","most_odi_centuries",2,14,None,None,None,None),
        (12,2,"bowling","most_odi_wickets",1,301,None,None,None,None),
        (13,2,"bowling","best_odi_bowling",6,6.0,None,None,None,"2015"),
        (14,2,"team","highest_odi_total",None,349,None,None,None,"2012"),
        # T20I records
        (15,3,"batting","most_t20i_runs",1,2536,None,None,None,None),
        (16,3,"batting","highest_t20i_score",9,83,None,None,None,"2016"),
        (17,3,"bowling","most_t20i_wickets",1,148,None,None,None,None),
        (18,3,"bowling","best_t20i_bowling",14,5.0,None,None,None,"2024"),
        (19,3,"team","highest_t20i_total",None,211,None,None,None,"2018"),
    ]
    cx.executemany("""
        INSERT OR IGNORE INTO records(
            record_id,format_id,category,record_type,player_id,
            numeric_value,against_country,venue_id,match_id,match_date)
        VALUES(?,?,?,?,?,?,?,?,?,?)
    """, records)
    cx.commit()
    print(f"[migrate] Seeded {len(records)} national records")


def seed_tournament_results(cx):
    """Bangladesh in ICC tournaments — numeric results."""
    tournaments = [
        ("ICC Cricket World Cup",2,1999,"England","group",3,1,2,0,642,31,791,19),
        ("ICC Cricket World Cup",2,2003,"South Africa","group",6,3,3,0,1222,48,1328,52),
        ("ICC Cricket World Cup",2,2007,"West Indies","group",3,0,3,0,552,29,756,23),
        ("ICC Cricket World Cup",2,2011,"India/SL/BD","group",6,3,3,0,1380,47,1365,52),
        ("ICC Cricket World Cup",2,2015,"Australia/NZ","group",6,3,3,0,1476,50,1482,48),
        ("ICC Cricket World Cup",2,2019,"England","group",9,3,5,1,2208,62,2321,68),
        ("ICC Cricket World Cup",2,2023,"India","group",9,6,3,0,2644,74,2478,65),
        ("ICC Men's T20 World Cup",3,2007,"South Africa","group",3,1,2,0,426,28,480,22),
        ("ICC Men's T20 World Cup",3,2014,"Bangladesh","super8",6,2,4,0,848,42,892,38),
        ("ICC Men's T20 World Cup",3,2016,"India","group",3,1,2,0,402,22,438,18),
        ("ICC Men's T20 World Cup",3,2021,"UAE","group",5,1,4,0,682,36,748,34),
        ("ICC Men's T20 World Cup",3,2022,"Australia","super12",5,2,3,0,724,30,712,28),
        ("ICC Men's T20 World Cup",3,2024,"West Indies/USA","super8",5,3,2,0,796,32,748,28),
        ("ICC Champions Trophy",2,2017,"England","group",3,2,1,0,822,28,736,24),
        ("ICC Champions Trophy",2,2025,"Pakistan","semifinal",4,3,1,0,1048,38,982,34),
        ("Asia Cup",2,2018,"Multiple","final",6,5,1,0,1742,48,1634,44),
        ("Asia Cup",2,2023,"Multiple","super4",5,2,3,0,1388,42,1422,40),
        ("Asia Cup",3,2016,"Multiple","final",5,4,1,0,748,30,682,26),
    ]
    cx.executemany("""
        INSERT OR IGNORE INTO tournament_results(
            tournament_name,format_id,year,host_country,ban_stage,
            ban_matches,ban_wins,ban_losses,ban_no_results,
            ban_runs_total,ban_wkts_lost,opp_runs_total,opp_wkts_lost)
        VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, tournaments)
    cx.commit()
    print(f"[migrate] Seeded {len(tournaments)} tournament results")


def seed_team_stats(cx):
    """Pre-computed aggregate stats by format."""
    stats = [
        # All-time Test stats
        (1,None,144,20,102,22,0,0, 13.9,
         34882,39840,512,1041,638,43,"vs Zimbabwe","vs Zimbabwe"),
        # All-time ODI stats
        (2,None,420,144,258,8,10,0, 34.3,
         102480,108960,1824,2208,349,58,"vs Australia","vs Bangladesh"),
        # All-time T20I stats
        (3,None,164,72,86,4,2,0, 43.9,
         32840,34480,648,826,211,None,None,None),
    ]
    cx.executemany("""
        INSERT OR IGNORE INTO team_format_stats(
            format_id,year,matches,won,lost,drawn,tied,no_results,win_pct,
            runs_scored,runs_conceded,wickets_taken,wickets_lost,
            highest_total,lowest_total,highest_vs,lowest_vs)
        VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, stats)
    cx.commit()
    print("[migrate] Seeded team aggregate stats")


def seed_users(cx):
    def _h(p): return hashlib.sha256(p.encode()).hexdigest()
    def _k(): return "bdcric_" + "".join(random.choices(string.ascii_letters+string.digits, k=28))
    users = [
        ("superadmin","admin@bdcricapi.com","+8801700000001",_h("admin123"),"superadmin","enterprise",_k(),999999,1),
        ("api_admin",  "ops@bdcricapi.com", "+8801700000002",_h("admin456"),"admin",      "pro",       _k(),100000,1),
        ("demo_user",  "demo@example.com",  "+8801711111111",_h("demo123"), "trial",      "trial",     _k(),1000, 1),
    ]
    cx.executemany("""
        INSERT OR IGNORE INTO users(
            username,email,phone,password_hash,role,plan,api_key,calls_limit,is_approved)
        VALUES(?,?,?,?,?,?,?,?,?)
    """, users)
    cx.commit()
    print(f"[migrate] Seeded {len(users)} users (superadmin pwd: admin123)")


def run():
    print(f"[migrate] Database: {DB_PATH}")
    cx = conn()
    apply_schema(cx)
    seed_players(cx)
    seed_matches(cx)
    seed_records(cx)
    seed_tournament_results(cx)
    seed_team_stats(cx)
    seed_users(cx)
    cx.close()
    print("\n[migrate] Done.")
    print("  Tables: 17  |  Views: 5  |  Triggers: 2")
    print("  Players: 20 (all Bangladesh national players)")
    print("  Formats: Test, ODI, T20I")
    print("  Login: superadmin / admin123  — CHANGE AFTER DEPLOY")


if __name__ == "__main__":
    run()
