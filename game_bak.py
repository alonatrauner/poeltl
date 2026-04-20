from random import choice

from players import players_full_dict
from variables import PARTIAL, WRONG, CORRECT

from datetime import datetime
from dateutil.relativedelta import relativedelta

def generate_random_player():
    return players_full_dict[choice(list(players_full_dict.keys()))]


class Game:
    guess_num: int
    correct: bool
    score: str

    player: dict
    guesses: dict

    input_enabled: bool

    def __init__(self):
        self.guesses = {}
        self.guess_num = 1
        self.correct = False

        self.player = generate_random_player()
        self.player["gender"] = self.player["gender"]

        self.score = "{name}\n".format(name=self.player["name"])

        self.input_enabled = True

    def guess(self, player_id: int):
        if self.guess_num > 8:
            return 

        self.guesses[str(self.guess_num)] = players_full_dict[player_id]
        self.guesses[str(self.guess_num)]["gender"] = (self.guesses[str(self.guess_num)]["gender"])

        self.score += self.score_guess(self.guesses[str(self.guess_num)])

        if self.guesses[str(self.guess_num)]["id"] == self.player["id"]:
            self.input_enabled = False
            self.correct = True  # Fixed: was setting local variable instead of self.correct
        elif self.guess_num >=8:
            self.input_enabled = False
            self.correct = False
        else:
            self.guess_num += 1

    def check_name(self):
        if self.guesses[str(self.guess_num)]["name"] == self.player["name"]:
            self.guesses[str(self.guess_num)]["name_accuracy"] = "green"
            return CORRECT

        self.guesses[str(self.guess_num)]["name_accuracy"] = ""
        return WRONG

    def check_team(self):
        if self.guesses[str(self.guess_num)]["team"] == self.player["team"]:
            self.guesses[str(self.guess_num)]["team_accuracy"] = "green"
            return CORRECT

        if self.player["prev_teams"].__contains__(self.guesses[str(self.guess_num)]["team_id"]):
            self.guesses[str(self.guess_num)]["team_accuracy"] = "yellow"
            return PARTIAL

        self.guesses[str(self.guess_num)]["team_accuracy"] = ""
        return WRONG

    def check_eats_in(self):
        if self.guesses[str(self.guess_num)]["eats_in"] == self.player["eats_in"]:
            self.guesses[str(self.guess_num)]["eats_in_accuracy"] = "green"
            return CORRECT

        self.guesses[str(self.guess_num)]["eats_in_accuracy"] = ""  # Fixed: was "eats_accuracy"
        return WRONG

    def check_area(self):
        if self.guesses[str(self.guess_num)]["area"] == self.player["area"]:
            self.guesses[str(self.guess_num)]["area_accuracy"] = "green"
            return CORRECT

        area_guess = self.guesses[str(self.guess_num)]["area"]
        actual_area = self.player["area"]
        if (
            (area_guess == "Center" and actual_area in ["North", "South"])
            or (area_guess in ["North", "South"] and actual_area == "Center")
        ):
            self.guesses[str(self.guess_num)]["area_accuracy"] = "yellow"
        else:
            self.guesses[str(self.guess_num)]["area_accuracy"] = ""

        return WRONG

    def check_gender(self):
        if self.guesses[str(self.guess_num)]["gender"] == self.player["gender"]:
            self.guesses[str(self.guess_num)]["gender_accuracy"] = "green"
            return CORRECT

        self.guesses[str(self.guess_num)]["gender_accuracy"] = ""
        return WRONG

    def check_age(self):
        if self.guesses[str(self.guess_num)]["age"] == self.player["age"]:
            self.guesses[str(self.guess_num)]["age_accuracy"] = "green"
            return CORRECT

        if self.guesses[str(self.guess_num)]["age"] < self.player["age"]:
            self.guesses[str(self.guess_num)]["age_direction"] = "↑"
        else:
            self.guesses[str(self.guess_num)]["age_direction"] = "↓"

        if abs(self.guesses[str(self.guess_num)]["age"] - self.player["age"]) <= 2:
            self.guesses[str(self.guess_num)]["age_accuracy"] = "yellow"
            return PARTIAL

        self.guesses[str(self.guess_num)]["age_accuracy"] = ""
        return WRONG

    def check_pazam(self, guess, player):
        """Fixed pazam checking method that considers academic year (Sep-Aug)"""
        guess_pazam_raw = guess["pazam"]
        actual_pazam_raw = player["pazam"]
        
        print(f"Player chosen: {player['name']}")
        print(f"Guess pazam: {guess_pazam_raw}, Actual pazam: {actual_pazam_raw}")
        
        # Normalize both strings into datetime objects
        try:
            guess_date = datetime.strptime(guess_pazam_raw, "%b %y")
            actual_date = datetime.strptime(actual_pazam_raw, "%b %y")
        except ValueError:
            guess["pazam_accuracy"] = ""
            return WRONG

        print(f"guess date: {guess_date}")
        print(f"actual date: {actual_date}")

        # Check for exact match
    #    if guess_date == actual_date:
    #        guess["pazam_accuracy"] = "green"
    #        guess["pazam_direction"] = ""
    #        return CORRECT
        
        # Convert to academic year logic (Sep = start of year)
        def get_academic_year_month(date_obj):
            if date_obj.month >= 9:  # Sep, Oct, Nov, Dec
                return (date_obj.year, date_obj.month - 8)  # Sep=1, Oct=2, Nov=3, Dec=4
            else:  # Jan, Feb, Mar, Apr, May, Jun, Jul, Aug
                return (date_obj.year - 1, date_obj.month + 4)  # Jan=5, Feb=6, ..., Aug=12
        
        guess_academic = get_academic_year_month(guess_date)
        actual_academic = get_academic_year_month(actual_date)
        print ("guess academic:", guess_academic)
        print ("actual academic:", actual_academic)
        print (guess_academic[0]) # year guess
        
        if guess_academic[0] == actual_academic[0] and guess_academic[1] == actual_academic[1]:
        #if guess_date == actual_date
            guess["pazam_accuracy"] = "green"
            guess["pazam_direction"] = ""
            return CORRECT 
        # Calculate difference in academic year terms
     #   if guess_academic[0] == actual_academic[0]:  # Same academic year
    #        month_diff = abs(guess_academic[1] - actual_academic[1]) # month
    #    else:
            # Different academic years - calculate full difference
     #       year_diff = abs(guess_academic[0] - actual_academic[0]) # year
     #       if year_diff == 1:
                # Adjacent academic years
      #          if guess_academic[0] < actual_academic[0]: # guess year < actual year
      #              month_diff = (12 - guess_academic[1]) + actual_academic[1] # month diff is 12 - guess month academic + actual academic month 
      #          else:
       #             month_diff = (12 - actual_academic[1]) + guess_academic[1] # month diff is 12 - actual academic month + guess month academic
      #      else:
                # More than 1 academic year apart
        #        month_diff = year_diff * 12
        # Calculate total months difference
        guess_total_months = guess_academic[0] * 12 + guess_academic[1]
        actual_total_months = actual_academic[0] * 12 + actual_academic[1]
        month_diff = abs(guess_total_months - actual_total_months)
        print(f"academic month diff: {month_diff}")
        
        # Check if guess is within 2 months in academic year terms
        if month_diff <= 2:
            guess["pazam_accuracy"] = "yellow"
            guess["pazam_direction"] = "↑" if guess_date < actual_date else "↓"
            return PARTIAL
        else:
            guess["pazam_accuracy"] = ""
            #self.guesses[str(self.guess_num)]["age_accuracy"] = ""
            guess["pazam_direction"] = "↑" if guess_date < actual_date else "↓"
            return WRONG

    def check_num(self):
        if self.guesses[str(self.guess_num)]["num"] == self.player["num"]:
            self.guesses[str(self.guess_num)]["num_accuracy"] = "green"
            return CORRECT

        if self.guesses[str(self.guess_num)]["num"] < self.player["num"]:
            self.guesses[str(self.guess_num)]["num_direction"] = "↑"
        else:
            self.guesses[str(self.guess_num)]["num_direction"] = "↓"  # Fixed: was "ht_direction"

        if abs(self.guesses[str(self.guess_num)]["num"] - self.player["num"]) <= 2:
            self.guesses[str(self.guess_num)]["num_accuracy"] = "yellow"
            return PARTIAL

        self.guesses[str(self.guess_num)]["num_accuracy"] = ""
        return WRONG

    def get_guess_num(self):
        return self.guess_num

    def get_score(self):
        return self.score

    def is_game_over(self):
        """Check if the game is over (either won or max guesses reached)"""
        return not self.input_enabled

    def is_won(self):
        """Check if the game was won (correct guess made)"""
        return self.correct

    def is_lost(self):
        """Check if the game was lost (max guesses reached without correct answer)"""
        return not self.input_enabled and not self.correct

    def get_remaining_guesses(self):
        """Get the number of remaining guesses"""
        return max(0, 8 - (self.guess_num - 1))


    def score_guess(self, guess: dict):
        score_result = (self.check_name() + 
                       self.check_gender() + 
                       self.check_team() + 
                       self.check_eats_in() + 
                       self.check_area() + 
                       self.check_age() + 
                       self.check_pazam(guess, self.player) + 
                       self.check_num())
        
        print(score_result)
        return score_result + " " + guess["name"]
