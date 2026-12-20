import duckdb

def run():

    # retrieve top 10 most listened song
    con = duckdb.connect("data/listenbrainz.duckdb")

    con.sql("""
    SELECT MAX(dt.track_name) AS track_name, MAX(dt.artist_name) AS artist_name, COUNT(*) AS n_listens
    FROM fact_listens AS fl 
    LEFT JOIN dim_track as dt
    ON fl.recording_msid = dt.recording_msid
    GROUP BY fl.recording_msid 
    ORDER BY n_listens DESC
    LIMIT 10
    """).show()

    # Per hour
    con.sql("""
    SELECT HOUR(listened_at) AS hour_listened, COUNT(*) AS n_listens
    FROM fact_listens
    GROUP BY hour_listened
    ORDER BY hour_listened 
    """).show()

    # Per day 

    con.sql("""
    SELECT CAST(listened_at AS DATE) AS listen_day, COUNT(*) AS n_listens
    FROM fact_listens
    GROUP BY listen_day
    ORDER BY n_listens DESC
    LIMIT 10
    """).show()

    con.close()

if __name__ == "__main__":
    run()