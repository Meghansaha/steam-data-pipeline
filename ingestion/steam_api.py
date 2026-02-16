def fetch_games_data(user_id, api_key):
    """
    Fetch owned games and associated metadata for a Steam user.
    This function queries the Steam Web API to retrieve the list of games owned by a
    given Steam account, then queries the Steam Store API for each owned game's
    metadata (header image, detailed description, genres). The function creates
    two Polars DataFrames: one describing the player's owned games and one with
    per-game metadata.

    Parameters
    ----------
    user_id : str
        Steam ID (steamid) of the player whose owned games should be retrieved.
        It will be formatted into the
        request URL.
    api_key : str
        Steam Web API key used to authenticate the GetOwnedGames request.
    Returns
    -------
    tuple[pl.DataFrame, pl.DataFrame]
        A tuple (df_player_games, df_games_data) where:
        - df_player_games contains the player's owned games with columns
          ['appid', 'name', 'playtime_forever', 'rtime_last_played'].
        - df_games_data contains game metadata with columns
          ['image_url', 'description', 'genres'] aligned in the same order as
          df_player_games (i.e., rows correspond by game index).
    Raises
    ------
    ValueError
        Raised when the initial player-owned-games request returns a non-200 HTTP
        status code. The error message includes the returned status code.
    requests.exceptions.RequestException
        May be raised for network issues or other request-level
        problems when calling either the Steam Web API or the Store API.
    KeyError, IndexError
        May be raised if expected keys are missing from the JSON responses returned
        by the Steam APIs (for example, when an app has no 'data' block or fields
        are absent).
    json.JSONDecodeError
        May be raised if a response body cannot be decoded as JSON.
    Side effects
    ------------
    - Performs network I/O: one request to the Steam Web API and one request per
      owned game to the Steam Store API.
    - Prints simple progress messages indicating success/failure for each game's
      metadata request.
    - Sleeps for ~2 seconds between successive Store API requests to avoid
      aggressive polling/rate limiting.
    Notes
    -----
    - The function relies on the `requests` library for HTTP calls and `polars`
      (imported as `pl`) for DataFrame construction.
    - The Steam Store API responses are keyed by numeric appid strings; missing or
      unexpected Store responses can lead to KeyError when extracting metadata.
    - Depending on the number of owned games, execution can take significant time
      due to the per-game requests and the inserted sleep calls.
    - Consider handling/limiting the number of per-game requests or caching results
      if calling this frequently.
    Example
    -------
    df_player_games, df_games_data = fetch_player_data(USER_ID="7656119XXXXXXXXXX", API_KEY="YOUR_KEY")
    """
    ## Imports----
    import requests
    import polars as pl
    import time

    ## Player Data----
    url_player_data = f"https://api.steampowered.com/IPlayerService/GetOwnedGames/v1/?key={api_key}&steamid={user_id}&include_appinfo=true&include_played_free_games=true"

    player_response = requests.get(url_player_data)
    player_status_ok = player_response.status_code == 200

    if not player_status_ok:
        player_status = player_response.status_code
        raise ValueError(
            f"Player data could not be retrieved.\nReturned player response status: {player_status}"
        )

    player_response_json = player_response.json()

    player_games_dict = player_response_json["response"]["games"]

    df_player_games = pl.DataFrame(player_games_dict).select(
        "appid", "name", "playtime_forever", "rtime_last_played"
    )

    ## Game Data----
    # First, need to grab all the game IDs from player data
    owned_game_ids = df_player_games["appid"].to_list()
    owned_game_names = df_player_games["name"].to_list()
    game_responses = {}

    # Then iterate through to get all the responses
    for (
        app_id,
        name,
    ) in zip(owned_game_ids, owned_game_names):
        response = requests.get(
            f"https://store.steampowered.com/api/appdetails?appids={app_id}"
        )
        game_responses[name] = response.json()

        if response.status_code == 200:
            print(f"{name} game data successfully retrieved!")

        else:
            print(
                f"{name} game data NOT successfully retrieved!\nStatus code: {response.status_code}"
            )

        time.sleep(2)

    # Pulling game data with dict comps
    game_image_urls = [
        game_responses[name][str(app_id)]["data"]["header_image"]
        for name, app_id in zip(owned_game_names, owned_game_ids)
    ]

    game_descriptions = [
        game_responses[name][str(app_id)]["data"]["detailed_description"]
        for name, app_id in zip(owned_game_names, owned_game_ids)
    ]

    game_genres = [
        game_responses[name][str(app_id)]["data"]["genres"]
        for name, app_id in zip(owned_game_names, owned_game_ids)
    ]

    df_games_data = pl.DataFrame(
        {
            "image_url": game_image_urls,
            "description": game_descriptions,
            "genres": game_genres,
        }
    )

    return (df_player_games, df_games_data)
