import duckdb

def run():

    con = duckdb.connect("data/listenbrainz.duckdb")
    con.sql("SELECT * FROM 'data/clean/listens.parquet' LIMIT 5").show()

    # dim table
    con.sql("""CREATE OR REPLACE TABLE dim_track AS
    SELECT recording_msid, MAX(track_name) AS track_name, MAX(artist_name) AS artist_name, MAX(release_name) AS release_name, MAX(release_mbid) AS release_mbid, MAX(recording_mbid) AS recording_mbid
    FROM 'data/clean/listens.parquet'
    GROUP BY recording_msid
    """) 
    con.sql("SELECT * FROM dim_track LIMIT 5").show()
    con.sql("SELECT Count(*) AS n_tracks, Count(DISTINCT recording_msid) AS n_recording_msid FROM dim_track").show()

    # fact_table
    con.sql(""" CREATE OR REPLACE TABLE fact_listens AS 
    SELECT listened_at, recording_msid, user_name
    FROM 'data/clean/listens.parquet'""")
    con.sql("SELECT * FROM fact_listens LIMIT 5").show()

    # join
    con.sql(""" SELECT COUNT(*) AS n_orphans
    FROM fact_listens AS fl
    LEFT JOIN dim_track AS dt
    ON fl.recording_msid = dt.recording_msid
    WHERE dt.recording_msid IS NULL """).show()

    con.close()

if __name__ == "__main__":
    run()