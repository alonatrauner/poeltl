import os
from flask import Flask, url_for, render_template, redirect, request, make_response
from flask_restful import Api

import uuid # user id
from datetime import datetime
import hashlib

from api import SearchForPlayer, GenerateRandomPlayerInfo, GenerateRandomTeamInfo, SearchForTeam
from game import Game
from players import players_full_dict, player_list, player_id_dict

import time

app = Flask(__name__)
api = Api(app)

api.add_resource(SearchForPlayer, "/player/<int:player_id>")
api.add_resource(SearchForTeam, "/team/<int:team_id>")
api.add_resource(GenerateRandomPlayerInfo, "/info")
api.add_resource(GenerateRandomTeamInfo, "/team")



def get_daily_chosen_player():
    today = datetime.now().strftime('%Y-%m-%d') 
    # format "2025-07-30"
    # Create consistent seed from today's date
    seed = int(hashlib.md5(today.encode()).hexdigest()[:8], 16)
    print (seed)

    player_keys = list(players_full_dict.keys())
    print (player_keys)
    daily_player_key = player_keys[seed % len(player_keys)]
    print (daily_player_key)
    return players_full_dict[daily_player_key]

chosen_player = get_daily_chosen_player()  # Pick chosen player that everyone will guess
user_games = {}  # Store each user's individual game

print(f"Daily chosen player for {datetime.now().strftime('%Y-%m-%d')}: {chosen_player['name']}")


def get_or_create_user_game(user_id):
    today = datetime.now().strftime('%Y-%m-%d')
    """Get existing game for this user OR create a fresh new game"""

    if user_id not in user_games:
        # NEW USER: Create completely fresh Game instance
        print(f"Creating new game for user {user_id}") # creating new game
        user_games[user_id] = {'game': Game(), 'date': today}
        user_games[user_id]['game'].player = chosen_player  # Set to shared chosen player

    else:
        # EXISTING USER: Check if it's a new day
        if user_games[user_id]['date'] != today:
            print(f"New day! Resetting game for user {user_id}")
            user_games[user_id] = {'game': Game(), 'date': today}
            user_games[user_id]['game'].player = chosen_player
    return user_games[user_id]['game']


@app.route('/')
def render_main_page():
    user_id = request.cookies.get('user_id')
    print(f"Cookie from browser: {user_id}")

    if not user_id:
        user_id = str(uuid.uuid4())
        print(f"Generated new user id: {user_id}")

    # Get user's game (will be reset if new day)
    user_game = get_or_create_user_game(user_id)

    resp = make_response(render_template("mainpage.html",
                      data=user_game.guesses,
                      input_enabled=user_game.input_enabled,
                      guess_num=user_game.get_guess_num(),
                      player_list=player_list))

    if not request.cookies.get('user_id'):
        resp.set_cookie('user_id', user_id, max_age=60*60*24*7)

    return resp


@app.route('/guess/<int:player_id>', methods=["POST"])
def render_main_page_guess(player_id: int):
    user_id = request.cookies.get('user_id', str(uuid.uuid4()))
    current_time = time.time()	
    
    # CHANGED: Use user's game instead of global game
    user_game = get_or_create_user_game(user_id)
    user_game.guess(player_id)
    
    resp = make_response(redirect(url_for('render_main_page')))
    if not request.cookies.get('user_id'):
        resp.set_cookie('user_id', user_id, max_age=60*60*24*7)
    
    return resp


@app.context_processor
def override_url_for():
    return dict(url_for=dated_url_for)


def dated_url_for(endpoint, **values):
    if endpoint == 'static':
        filename = values.get('filename', None)
        if filename:
            file_path = os.path.join(app.root_path,
                                     endpoint, filename)
            values['q'] = int(os.stat(file_path).st_mtime)
    return url_for(endpoint, **values)

# Add this route to your server.py file

@app.route('/static/players.js')
def serve_players_js():
    """Dynamically generate players.js from the backend data"""
    # Get player names and IDs from your players_full_dict
    player_js_content = "// Auto-generated player data\n"
    player_js_content += "const playerData = {\n"

    # Assuming players_full_dict structure has player names
    # Adjust these field names based on your actual data structure
    for player_id, player_info in players_full_dict.items():
        # You might need to adjust how you get the player name
        # It could be player_info['name'], player_info['player_name'], etc.
        player_name = player_info.get('name', '')  # Adjust this line based on actual structure
        if player_name:
            player_js_content += f'    "{player_name}": "{player_id}",\n'

    player_js_content = player_js_content.rstrip(',\n') + '\n'
    player_js_content += "};\n\n"
    player_js_content += "const completions = Object.keys(playerData);\n"
    player_js_content += "window.playerData = playerData;\n"
    player_js_content += "window.completions = completions;\n"
    player_js_content += 'console.log("Players.js loaded with", completions.length, "players");\n'

    response = make_response(player_js_content)
    response.headers['Content-Type'] = 'application/javascript'
    return response

if __name__ == '__main__':
    #override_url_for('static', filename='mainpage.css')

    app.run('0.0.0.0')
