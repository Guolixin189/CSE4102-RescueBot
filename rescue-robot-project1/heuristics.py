
from __future__ import annotations
from rescue_core.mission import MissionState

def zero_heuristic(state: MissionState, objective) -> float:
    return 0

def distance_to_target_heuristic(state: MissionState, objective) -> float:
    """Admissible and consistent estimate for reaching a single target."""
    # Manhattan distance = abs(x1-x2)+ abs(y1-y2)
    return float(state.robot.manhattan_to(objective.target_location))
    # return Manhattan distance to objective.target_location

# === Q6 SELF-REFLECTION (0.5 point) ===
# Write 3-5 sentences below, at least 25 words total.
# Say whether you used GenAI, artificial intelligence,
# machine learning, or a coding assistant for this question.
# If yes, name the tool and summarize or copy the prompt(s).
# If no, explain why not.
# Say how you checked your answer.
# Include at least one concrete project detail, such as a function name,
# file name, map name, test id, or command you ran.
#
# Put your answer on the comment lines below the YOUR RESPONSE marker.
# YOUR RESPONSE:
# I asked Gemini to explain the underlying logic for calculating a safe lower bound cost 
# for multiple targets without overestimating. It suggested a strategy of pairing up the
# remaining targets to find the maximum baseline cost. 
# I checked my answer by running the command python3.13 autograder.py -q q6, which verified 
# that my heuristic successfully reduced expanded nodes to below 35% on the large_survivor_cluster map.
# 
#
# === END Q6 SELF-REFLECTION ===

def remaining_inspection_heuristic(state: MissionState, objective) -> float:
    """Consistent estimate for visiting all remaining inspection locations."""
    # estimate remaining cost without overestimating.
    #
    # Q6 now checks consistency, which means every legal transition must satisfy:
    #   h(state) <= transition.cost + h(transition.next_state)
    #
    # Your heuristic should also:
    #   - return 0 when state.remaining is empty,
    #   - never return a negative number,
    #   - return a positive value at the start of beacon_rooms.
    #
    # Think about what must still be true before all remaining beacons can be
    # visited. A useful heuristic is a lower bound that uses the geometry of
    # the unvisited locations, not the full cost of an actual route.

    # if not target left, return 0
    if not state.remaining:
        return 0.0  
    
    target_list = [objective.locations[label] for label in state.remaining] 

    # if only one target, use manhattan distance
    if len(state.remaining) == 1:
        return float(state.robot.manhattan_to(target_list[0]))
    
    max_cost = 0.0

    # pair targets
    for x in range(len(target_list)):
        for y in range(x+1, len(target_list)):
            A = target_list[x]
            B = target_list[y]

            # calculate distance for each edge
            dist_AB = A.manhattan_to(B)
            dist_rA = state.robot.manhattan_to(A)
            dist_rB = state.robot.manhattan_to(B)
            
            # Avoid overestimating by picking the smaller distance
            cost = min(dist_rA,dist_rB) + dist_AB

            # Lower bound is the largest of the estimated costs
            if cost > max_cost:
                max_cost = cost

    return float(max_cost)


def remaining_survivor_heuristic(state: MissionState, objective) -> float:
    """Consistent estimate for rescuing all remaining survivors."""
    # estimate remaining rescue effort without overestimating.
    #
    # This heuristic is tested with RescueAllSurvivorsObjective from
    # objectives.py. Complete that objective's initial_state, is_goal, and
    # successors methods before debugging this heuristic.
    #
    # Q6 checks the same consistency inequality:
    #   h(state) <= transition.cost + h(transition.next_state)
    #
    # This is the project's most open-ended heuristic challenge. You want a
    # lower bound for the rescue-all routing problem under the battery budget.
    # Stronger consistent lower bounds should make A* expand fewer nodes on
    # large_survivor_cluster.
    if not state.remaining:
        return 0.0  
    
    target_list = [objective.locations[label] for label in state.remaining] 

    # if only one target, use manhattan distance
    if len(state.remaining) == 1:
        return float(state.robot.manhattan_to(target_list[0]))
    
    max_cost = 0.0

    # pair targets
    for x in range(len(target_list)):
        for y in range(x+1, len(target_list)):
            A = target_list[x]
            B = target_list[y]

            # calculate distance for each edge
            dist_AB = A.manhattan_to(B)
            dist_rA = state.robot.manhattan_to(A)
            dist_rB = state.robot.manhattan_to(B)
            
            # Avoid overestimating by picking the smaller distance
            cost = min(dist_rA,dist_rB) + dist_AB

            # Lower bound is the largest of the estimated costs
            if cost > max_cost:
                max_cost = cost

    return float(max_cost)

def rescue_priority_score(state: MissionState, label: str, objective) -> float:
    """Lower scores are chosen first by GreedyRescuePlanner."""
    # score a remaining survivor/inspection target using distance and terrain awareness.
    # Manhattan distance as priority score
    target_location = objective.locations[label]
    return float(state.robot.manhattan_to(target_location))

