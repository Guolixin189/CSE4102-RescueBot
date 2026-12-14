from __future__ import annotations
import math

import evaluation
from rescue_core.actions import ACTION_ORDER

from evaluation import manhattan_distance

class Agent:
    def get_action(self, game_state):
        raise NotImplementedError


# === Q1 SELF-REFLECTION (1 point) ===
# Write 3-5 sentences below, at least 25 words total.
# This is a no-GenAI/coding-assistant assignment.
# State that you did not use GenAI, AI tools, coding assistants,
# posted solutions, or online resources that solve this project.
# Say how you checked your answer using course/local project resources.
# Include at least one concrete project detail, such as a function name,
# file name, map name, test id, or command you ran.
# Include one sentence explaining the Q1 reflex-agent concept in your own words.
#
# YOUR RESPONSE:
# I did not use GenAI, AI tools, coding assistants, posted solutions, or online project-solving resources for Q1.
# In Q1, I implemented evaluation_function. A reflex agent makes decisions by scoring next valid steps, pick the move that has the largest score.
# I used function manhattan_distance imported from evaluateion.py to calculate the manhattan distacne from the robot to survivors, robot to hazards, and robot to base, each move 
# has a corresponding score, the robot will prioritize a move that results in a larger score. I also set a large penalty based on the number of remaining survivors, thus the robot will prioritize rescuing survivors. 
# I use python3.13 autograder.py -q q1 to check my code, making sure it passes all local tests
# === END Q1 SELF-REFLECTION ===

class ReflexRescueAgent(Agent):
    """A reflex agent chooses one action by scoring immediate successors."""

    def get_action(self, game_state):
        legal = game_state.get_legal_actions(0)
        if not legal:
            return "Stop"
        scores = [(self.evaluation_function(game_state, action), action) for action in legal]
        return max(scores, key=lambda item: (item[0], -ACTION_ORDER.index(item[1])))[1]

    def evaluation_function(self, current_game_state, action):
        """Return a number describing how desirable this immediate action is.

        Useful features include:
        - successor score,
        - distance to the nearest remaining survivor,
        - distance back to triage base after all survivors are secured,
        - distance to the nearest hazard,
        - remaining battery.
        """
        # TODO: Question 1

        # state after first move
        successor = current_game_state.generate_successor(0, action)

        # information from new state
        position = successor.get_robot_position()
        base = successor.get_base_position()
        survivors = successor.get_survivor_positions()
        score = successor.get_score()
        hazards = successor.get_hazard_positions()

        # avoid hazards, if distance between robot and hazard is less than or equal to 1, return big penalty
        for hazard in hazards:
            if manhattan_distance(position,hazard) <= 1:
                return -10000
        

        # if there is a remaining survivor
        if len(survivors) > 0:

            # having more survivors unrescued creates greater penalty 
            # thus, robot priorities rescuing survivors than finding shortest path
            score -= 500*len(survivors)

            # robot rescues the cloest survivor
            min_distance = manhattan_distance(position,survivors[0])
            for survivor in survivors:
                distance = manhattan_distance(position, survivor)
                if distance < min_distance:
                    min_distance = distance
            # return score - min_distance, the shorter the distance, the larger the score
            score -= 10*min_distance
        # if all survivors are rescued, calculate distance from robot to base
        else: 
            distance_base = manhattan_distance(position, base)
            score -= 10*distance_base

        return score

                


class MultiAgentSearchAgent(Agent):
    """Common settings for minimax, alpha-beta, and expectimax agents.

    depth counts RescueBot moves. A depth of 2 means RescueBot plans two of
    its own actions ahead, with every hazard agent moving after each one.
    """

    def __init__(self, eval_fn="score_evaluation_function", depth=2):
        if isinstance(eval_fn, str):
            self.evaluation_function = getattr(evaluation, eval_fn)
        else:
            self.evaluation_function = eval_fn
        self.depth = int(depth)


# === Q2 SELF-REFLECTION (1 point) ===
# Write 3-5 sentences below, at least 25 words total.
# This is a no-GenAI/coding-assistant assignment.
# State that you did not use GenAI, AI tools, coding assistants,
# posted solutions, or online resources that solve this project.
# Say how you checked your answer using course/local project resources.
# Include at least one concrete project detail, such as a function name,
# file name, map name, test id, or command you ran.
# Include one sentence explaining the Q2 minimax concept in your own words.
#
# YOUR RESPONSE:
# I did not use GenAI, AI tools, coding assistants, posted solutions, or online project-solving resources for Q2.
# A minimax algorithm has maximizer and minimizer, the minimax agent assumes that minimizer will act optimally against maximizer, thus the 
# minimax agent builds a search tree to simulate future moves and select the move that will maximize its score under the worst case scenario. 
# In Q2, I implemented MinimaxAgent.get_action function using a recursive minimax_helper function that alternates between the robot agent and 
# the hazard agents to simulate the maximizing and minimizing process. By checking agent_index == game_state.get_num_agents() - 1, I ensure the
# depth correctly decrements and the turn goes back to robot agent when it is the last hazard agent. Finally, get_action returns best_action with
# the largest score. 
# I use python3.13 autograder.py -q q2 to check my code, successfully passing all local tests.
# === END Q2 SELF-REFLECTION ===

class MinimaxAgent(MultiAgentSearchAgent):
    """Worst-case planner.

    RescueBot is agent 0 and maximizes value. Each hazard agent minimizes
    value. Cycle agent indices 0, 1, ..., get_num_agents() - 1; decrement
    depth only when the next turn returns to RescueBot.
    """

    def get_action(self, game_state):
        # TODO: Question 2
        # write a recursion helper function that simulates maximizer and minimizer and return score
        def minimax_helper(game_state, agent_index, depth): 
            # base case (win, loss, depth = 0)
            if(game_state.is_win() or game_state.is_loss() or depth == 0):
                return self.evaluation_function(game_state)
            
            # robot round to maximize score
            if(agent_index == 0):
                # a list to store robot successor scores
                scores = []
                # generate all legal actions for robot
                robot_legal_actions = game_state.get_legal_actions(0)
                if not robot_legal_actions:
                    # return score if no legal actions
                    return self.evaluation_function(game_state)
                # for all robot legal actions, generate robot successors
                for action in robot_legal_actions:
                    robot_successors = game_state.generate_successor(0, action)
                    # if there is no minimizer
                    if game_state.get_num_agents() == 1:
                        score = minimax_helper(robot_successors, 0, depth-1)
                    # let minimizer evaluate score for each robot successor
                    else: score = minimax_helper(robot_successors, 1, depth)
                    scores.append(score)
                # robot maximizes the score 
                return max(scores)
            
            # hazard round to minimize score
            if(agent_index > 0):
                # a list to store hazard successor scores
                scores = []
                # generate all legal actions for hazards
                hazard_legal_actions = game_state.get_legal_actions(agent_index)
                if not hazard_legal_actions:
                    # return score if no legal actions
                    return self.evaluation_function(game_state)
                # for all legal actions, generate hazard successors
                for action in hazard_legal_actions:
                    hazard_successors = game_state.generate_successor(agent_index, action)
                    # if this is the last hazard agent, depth - 1, go back to agent 0 (robot)
                    if agent_index == game_state.get_num_agents() - 1:
                        score = minimax_helper(hazard_successors, 0, depth-1)
                    # if not the last hazard, go to next hazard agent
                    else: 
                        score = minimax_helper(hazard_successors, agent_index+1, depth)
                    scores.append(score)
                # hazard agent minimizes score
                return min(scores)
        
        # get_action returns a valid move that maximizes score
        robot_legal_actions = game_state.get_legal_actions(0)
        # if there is no legal move, return stop
        if not robot_legal_actions:
                return "Stop"

        max_score = -float('inf')
        best_action = None
        # tarverse through all robot legal actions
        for action in robot_legal_actions:
            robot_successors = game_state.generate_successor(0,action)
            # evaluate the returned score by each action
            score = minimax_helper(robot_successors, 1, self.depth)
            # find the best action that has the largest score
            if score > max_score:
                max_score = score
                best_action = action

        return best_action



# === Q3 SELF-REFLECTION (1 point) ===
# Write 3-5 sentences below, at least 25 words total.
# This is a no-GenAI/coding-assistant assignment.
# State that you did not use GenAI, AI tools, coding assistants,
# posted solutions, or online resources that solve this project.
# Say how you checked your answer using course/local project resources.
# Include at least one concrete project detail, such as a function name,
# file name, map name, test id, or command you ran.
# Include one sentence explaining the Q3 alpha-beta concept in your own words.
#
# YOUR RESPONSE:
# I did not use GenAI, AI tools, coding assistants, posted solutions, or online project-solving resources for Q3.
# Alpha-beta pruning optimizes minimax search using alpha and beta, where alpha is max agent's best guaranteed score and beta is min
# agent's best guaranteed score; passing alpha and beta down the tree allow both agents to prune branches that will never be chosen.
# In Q3, I implemented get_action function using the recursive helper function alpha_beta_helper, I update alpha and return v if v > beta
#  during rebot agent's turn and update beta and return v if v < alpha during hazard agent's turn, pruning the unvisited branches.
# I verified my code by running python3.13 autograder.py -q q3 and confirming it passes all local tests.
#
# === END Q3 SELF-REFLECTION ===

class AlphaBetaAgent(MultiAgentSearchAgent):
    """Minimax with alpha-beta pruning.

    Return the same action as MinimaxAgent while pruning branches that
    cannot change the decision. Carry alpha across RescueBot's root actions
    as well as through recursive max nodes.
    """

    def get_action(self, game_state):
        # TODO: Question 3
        # write a recursion helper function that simulates maximizer and minimizer and return score
        def alpha_beta_helper(game_state, agent_index, depth, alpha, beta): 
            # base case (win, loss, depth = 0)
            if(game_state.is_win() or game_state.is_loss() or depth == 0):
                return self.evaluation_function(game_state)
            
            # robot round to maximize score
            if(agent_index == 0):
                #initialize v to be negative infnity
                v = -float('inf') 
                # generate all legal actions for robot
                robot_legal_actions = game_state.get_legal_actions(0)
                if not robot_legal_actions:
                    # return score if no legal actions
                    return self.evaluation_function(game_state)
                # for all robot legal actions, generate robot successors
                for action in robot_legal_actions:
                    robot_successors = game_state.generate_successor(0, action)

                    # if there is no minimizer
                    if game_state.get_num_agents() == 1:
                        score = alpha_beta_helper(robot_successors, 0, depth-1, alpha, beta)
                    # let minimizer evaluate score for each robot successor
                    else: score = alpha_beta_helper(robot_successors, 1, depth, alpha, beta)
                    # v is local max
                    v = max(score, v)
                    # if v > beta, return v because minimizer would choose beta over v, prun the rest
                    if v > beta:
                        return v
                    # update alpha if v > alpha
                    alpha = max(alpha,v)
                return v
            
            # hazard round to minimize score
            if(agent_index > 0):
                #initialize v to be infnity
                v = float('inf')
                # generate all legal actions for hazards
                hazard_legal_actions = game_state.get_legal_actions(agent_index)
                if not hazard_legal_actions:
                    # return score if no legal actions
                    return self.evaluation_function(game_state)
                # for all legal actions, generate hazard successors
                for action in hazard_legal_actions:
                    hazard_successors = game_state.generate_successor(agent_index, action)
                    # if this is the last hazard agent, depth - 1, go back to agent 0 (robot)
                    if agent_index == game_state.get_num_agents() - 1:
                        score = alpha_beta_helper(hazard_successors, 0, depth-1, alpha, beta)
                    # if not the last hazard, go to next hazard agent
                    else: 
                        score = alpha_beta_helper(hazard_successors, agent_index+1, depth, alpha, beta)
                    # v is local min
                    v = min(score, v)
                    # if v < alpha, return v because maximizer would choose alpha over v, prun the rest
                    if v < alpha:
                        return v
                    # update beta if v < beta
                    beta = min(beta,v)
                # hazard agent minimizes score
                return v
        
        # get_action returns a valid move that maximizes score
        robot_legal_actions = game_state.get_legal_actions(0)
        # if there is no legal move, return stop
        if not robot_legal_actions:
                return "Stop"

        max_score = -float('inf')
        best_action = None
        alpha = -float('inf')
        beta = float('inf')
        # tarverse through all robot legal actions
        for action in robot_legal_actions:
            robot_successors = game_state.generate_successor(0,action)
            # in case there is no minimizer
            if game_state.get_num_agents() == 1:
                score = alpha_beta_helper(robot_successors, 0, self.depth-1, alpha, beta)
            # evaluate the returned score by each action
            else: score = alpha_beta_helper(robot_successors, 1, self.depth, alpha, beta)
            # find the best action that has the largest score
            if score > max_score:
                max_score = score
                best_action = action
            alpha = max(max_score, alpha)
        return best_action


# === Q4 SELF-REFLECTION (1 point) ===
# Write 3-5 sentences below, at least 25 words total.
# This is a no-GenAI/coding-assistant assignment.
# State that you did not use GenAI, AI tools, coding assistants,
# posted solutions, or online resources that solve this project.
# Say how you checked your answer using course/local project resources.
# Include at least one concrete project detail, such as a function name,
# file name, map name, test id, or command you ran.
# Include one sentence explaining the Q4 expectimax concept in your own words.
#
# YOUR RESPONSE:
# I did not use GenAI, AI tools, coding assistants, posted solutions, or online project-solving resources for Q4.
# Expectimax assumes that hazard agents choose actions randomly with equal probability instead of always being optimal, robot agent still chooses the best action.
# In Q4, I implemented get_action function using the recursive helper function expectimax_helper, the only difference between expectimax_helper and minimax_helper
# is that the hazard agent calculates and returns the average score of all legal actions by sum(scores)/len(scores), meaning that the hazard agent chooses next move
# with equal probability. Robot agent plays optimally and always picks the best action with the largest score.
# I tested my code by running python3.13 autograder.py -q q4 and passed all local tests.
# === END Q4 SELF-REFLECTION ===

class ExpectimaxAgent(MultiAgentSearchAgent):
    """Expected-value planner.

    RescueBot is still a max agent. Hazard nodes are chance nodes: average
    all legal successor values, including when there are multiple hazards.
    """

    def get_action(self, game_state):
        # TODO: Question 4
        # write a recursion helper function that simulates maximizer and averager and return score
        def expectimax_helper(game_state, agent_index, depth): 
            # base case (win, loss, depth = 0)
            if(game_state.is_win() or game_state.is_loss() or depth == 0):
                return self.evaluation_function(game_state)
            
            # robot round to maximize score
            if(agent_index == 0):
                # a list to store robot successor scores
                scores = []
                # generate all legal actions for robot
                robot_legal_actions = game_state.get_legal_actions(0)
                if not robot_legal_actions:
                    # return score if no legal actions
                    return self.evaluation_function(game_state)
                # for all robot legal actions, generate robot successors
                for action in robot_legal_actions:
                    robot_successors = game_state.generate_successor(0, action)
                    # if there is no minimizer
                    if game_state.get_num_agents() == 1:
                        score = expectimax_helper(robot_successors, 0, depth-1)
                    # let minimizer evaluate score for each robot successor
                    else: score = expectimax_helper(robot_successors, 1, depth)
                    scores.append(score)
                # robot maximizes the score 
                return max(scores)
            
            # hazard round to average score 
            if(agent_index > 0):
                # a list to store hazard successor scores
                scores = []
                # generate all legal actions for hazards
                hazard_legal_actions = game_state.get_legal_actions(agent_index)
                if not hazard_legal_actions:
                    # return score if no legal actions
                    return self.evaluation_function(game_state)
                # for all legal actions, generate hazard successors
                for action in hazard_legal_actions:
                    hazard_successors = game_state.generate_successor(agent_index, action)
                    # if this is the last hazard agent, depth - 1, go back to agent 0 (robot)
                    if agent_index == game_state.get_num_agents() - 1:
                        score = expectimax_helper(hazard_successors, 0, depth-1)
                    # if not the last hazard, go to next hazard agent
                    else: 
                        score = expectimax_helper(hazard_successors, agent_index+1, depth)
                    scores.append(score)
                # calculate average score (sum of scores)/(num of scores)
                average = sum(scores)/len(scores)
                # hazard agent returns average score
                return average
        
        # get_action returns a valid move that maximizes score
        robot_legal_actions = game_state.get_legal_actions(0)
        # if there is no legal move, return stop
        if not robot_legal_actions:
                return "Stop"

        max_score = -float('inf')
        best_action = None
        # tarverse through all robot legal actions
        for action in robot_legal_actions:
            robot_successors = game_state.generate_successor(0,action)
            # evaluate the returned score by each action
            score = expectimax_helper(robot_successors, 1, self.depth)
            # find the best action that has the largest score
            if score > max_score:
                max_score = score
                best_action = action

        return best_action
