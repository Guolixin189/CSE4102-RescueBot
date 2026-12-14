from __future__ import annotations
import math


def manhattan_distance(a, b) -> int:
    return abs(a.row - b.row) + abs(a.col - b.col)


def score_evaluation_function(current_game_state):
    """Provided default evaluation: return the current game score."""
    return current_game_state.get_score()


# === Q5 SELF-REFLECTION (1 point) ===
# Write 3-5 sentences below, at least 25 words total.
# This is a no-GenAI/coding-assistant assignment.
# State that you did not use GenAI, AI tools, coding assistants,
# posted solutions, or online resources that solve this project.
# Say how you checked your answer using course/local project resources.
# Include at least one concrete project detail, such as a function name,
# file name, map name, test id, or command you ran.
# Include one sentence explaining the Q5 evaluation-function concept in your own words.
#
# YOUR RESPONSE:
# I did not use GenAI, AI tools, coding assistants, posted solutions, or online project-solving resources for Q5.
# A better evaluation function evaluates a variety of key features in current_game_state and return a weighted sum of these features, 
# bad feature such as being close to a hazard will decrease score while good feature such as having high battery level increases score.
# In Q5, I implemented better_evaluation_function, I design it to heavily avoid hazards, giving 500 penalty if robot is 1 block away from
# the hazard, I reward agent for minimizing the Manhatten distance to the closest survivor, and priorize rescuing survivor than finding 
# shortest path to next survivor by adding a len(survivors) * (-500) penality for unrescued survivors.
# I checked my code by running python3.13 autograder.py -q q5 and it passes all local tests, I also ran python3.13 rescue.py --map evaluation_gauntlet 
# --agent expectimax --depth 2 --eval better_evaluation_function --hazards random --seed 2 and python3.13 rescue.py --map two_fronts_station --agent expectimax 
# --depth 2 --eval better_evaluation_function --hazards random --seed 3 to ensure the agent does avoid hazards and priorize rescuing survivors.
# === END Q5 SELF-REFLECTION ===

def better_evaluation_function(current_game_state):
    """Design a stronger state evaluation function for Question 5."""
    # TODO: Question 5
    # key features in current_game_state
    score = current_game_state.get_score()
    position = current_game_state.get_robot_position()
    survivors = current_game_state.get_survivor_positions()
    base = current_game_state.get_base_position()
    hazards = current_game_state.get_hazard_positions()
    battery = current_game_state.get_battery()
    turns = current_game_state.get_turns()

    # avoid hazards, we lost if robot hits hazard
    for hazard in hazards:
        if manhattan_distance(position,hazard) == 0:
            return -10000
        # robot avoids being close to hazards
        elif manhattan_distance(position,hazard) <= 1:
            score -= 500

    # evaluate score with distance to the closest survivor, number of survivors, distance to base
    # if there is a survivor
    if len(survivors) > 0:
        # we want robot to prioritize rescuing survivors
        score += len(survivors) * (-500)
        # find the cloest survivor
        min_distance = manhattan_distance(position,survivors[0])
        for survivor in survivors:
                distance = manhattan_distance(position, survivor)
                if distance < min_distance:
                    min_distance = distance
        # the shorter the distance, the larger the score
        score += min_distance * (-10)
    # if all survivors are rescued, calculate distance from robot to base
    else:   
        distance_base = manhattan_distance(position, base)
        score += distance_base * (-10)

    # battery level the higher the better, encourage robot to find shorter path
    score += battery 
    # we want robot to rescue in fewer turns 
    score -= turns

    # return weighted sum of all features 
    return score
    
