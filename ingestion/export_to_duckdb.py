import os
import duckdb
from pathlib import Path
from dotenv import load_dotenv
from ingestion.steam_api import fetch_games_data


# Environment load----
# Get the directory containing this script
if "__file__" in globals():
    script_dir = Path(__file__).parent
else:
    # Fallback for interactive sessions
    script_dir = Path.cwd() / "ingestion"

load_dotenv(script_dir / "api_info.env")

# Query parameter work----
user_id = os.getenv("USER_ID")
api_key = os.getenv("API_KEY")


data_tuple = fetch_games_data(user_id, api_key)
df_player_data = data_tuple[0]
df_games_data = data_tuple[1]

# create a connection
con = duckdb.connect("data/steam_api_data.db")

# create tables and load data into them, then close.
con.execute("CREATE OR REPLACE TABLE player_table AS SELECT * FROM df_player_data")
con.execute("CREATE OR REPLACE TABLE games_table AS SELECT * FROM df_games_data")
con.close()
