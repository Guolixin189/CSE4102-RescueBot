from __future__ import annotations

import util
from learning_agents import ValueEstimationAgent


# === Q1 SELF-REFLECTION (0.5 point) ===
# Write at least 25 words below. Aim for 3-5 sentences.
# Say whether you used GenAI, artificial intelligence,
# machine learning, or a coding assistant for this question.
# If yes, name the tool and summarize or copy the prompt(s).
# If no, explain why not.
# Say how you checked your answer.
# Include at least one concrete project detail, such as a function name,
# file name, map name, test id, or command you ran.
#
# YOUR RESPONSE:
# I did not use GenAI, artificial intelligence, machine learning, or a coding assistanfor this question 
# because I understand how to compute Q values, extract optiomal actions from the maximum Q-value, and 
# I understand the Bellman update for V-iteration. For Q1, I implemented run_value_iteration(), compute_q_value_from_values(),
# and compute_action_from_values(). I referred to methods in mdp.py such as get_states, get_possible_actions,
# get_transition_states_and_probs, get_reward, and is_terminal. 
# I checked my answer by running python3.13 autograder.py -q q1 and python3.13 rescue.py --map triage_training --agent value --iterations 40 --graphics.
# The first test showed that I passed all local tests, and the second test showed that the RescueBot is walking on the correct path.
#
# === END Q1 SELF-REFLECTION ===

class RescueValuePlanner(ValueEstimationAgent):
    def __init__(self, mdp, discount=0.9, iterations=100):
        self.mdp = mdp
        self.discount = discount
        self.iterations = iterations
        self.values = util.Counter()
        self.run_value_iteration()

    def run_value_iteration(self):
        # run v-iteration for iterations(100) times to approach optiomal V
        # Vk+1(s) = Max a sum s'(T(s,a,s')[R(s,a,s') + gamma(Vk(s'))])
        for _ in range(self.iterations):
            # initialize a list to store new v-values
            newV = util.Counter()
            for state in self.mdp.get_states():
                # if state is terminal, no action to do
                if self.mdp.is_terminal(state):
                    newV[state] = 0
                # store new v-values into a different list
                else: 
                    # get possible actions for the state
                    actions = self.mdp.get_possible_actions(state)
                    if actions:
                        # initialize a list to store all q-values
                        q_values = []
                        for action in actions:
                            # compute and store all q-values of the state
                            q_values.append(self.compute_q_value_from_values(state, action))
                        # V = max Q(s,a)
                        newV[state] = max(q_values)
            # update the old list after each iteration
            self.values = newV

    def compute_q_value_from_values(self, state, action):
        # Q(s,a) = T(s,a,s')[R(s,a,s') + gamma(V(s'))]
        # initialize q-value and reward to 0
        q = 0
        r = 0

        # get next_state and its corresponding probability
        for next_state, prob in self.mdp.get_transition_states_and_probs(state, action):
            # compute reward of the state, use the reward to compute q-value
            r = self.mdp.get_reward(state, action, next_state)
            q += prob*(r+self.discount*self.get_value(next_state))

        return q

    def compute_action_from_values(self, state):
        # if state is terminal, no action to do, return none
        if self.mdp.is_terminal(state):
            return None
        # if state is non-terminal, compute q-values for all successor states 
        else: 
            actions = self.mdp.get_possible_actions(state)
            if not actions:
                return None
            # compute q-values for all sucessor states
            maxQ = self.compute_q_value_from_values(state,actions[0])
            bestAction = actions[0]
            # compare all q-values and find the largest one
            for action in actions:
                temp = self.compute_q_value_from_values(state,action)
                if temp > maxQ:
                    maxQ = temp
                    bestAction = action

            # return action with the largest q-value
            return bestAction
                

    def get_value(self, state):
        return self.values[state]

    def get_policy(self, state):
        return self.compute_action_from_values(state)

    def get_action(self, state):
        return self.compute_action_from_values(state)

    def get_q_value(self, state, action):
        return self.compute_q_value_from_values(state, action)


# === Q4 SELF-REFLECTION (0.5 point) ===
# Write at least 25 words below. Aim for 3-5 sentences.
# Say whether you used GenAI, artificial intelligence,
# machine learning, or a coding assistant for this question.
# If yes, name the tool and summarize or copy the prompt(s).
# If no, explain why not.
# Say how you checked your answer.
# Include at least one concrete project detail, such as a function name,
# file name, map name, test id, or command you ran.
#
# YOUR RESPONSE:
# I did not use GenAI, artificial intelligence, machine learning, or a coding
# assistant for this question because I already understood how round-robin
# value iteration cycles through states one at a time and updates values in
# place. For Q4, I implemented RoundRobinRescuePlanner.run_value_iteration
# inside mission_planning.py using states[i % len(states)] and 
# self.compute_q_value_from_values(). 
# I checked my answer by running python3.13 autograder.py -q q4 and passing all tests
# === END Q4 SELF-REFLECTION ===

class RoundRobinRescuePlanner(RescueValuePlanner):
    def run_value_iteration(self):
        # run v-iteration and update one state each time
        # Vk+1(s) = Max a sum s'(T(s,a,s')[R(s,a,s') + gamma(Vk(s'))])
        states = self.mdp.get_states()
        for i in range(self.iterations):
            # get the state we need to update in this iteration
            state = states[i % len(states)]
            # if state is terminal, no action to do
            if self.mdp.is_terminal(state):
                self.values[state] = 0
            # update new v-values
            else: 
                # get possible actions for the state
                actions = self.mdp.get_possible_actions(state)
                if actions:
                    # initialize a list to store all q-values
                    q_values = []
                    for action in actions:
                        # compute and store all q-values of the state
                        q_values.append(self.compute_q_value_from_values(state, action))
                    # V = max Q(s,a)
                    self.values[state] = max(q_values)


# === Q5 SELF-REFLECTION (0.5 point) ===
# Write at least 25 words below. Aim for 3-5 sentences.
# Say whether you used GenAI, artificial intelligence,
# machine learning, or a coding assistant for this question.
# If yes, name the tool and summarize or copy the prompt(s).
# If no, explain why not.
# Say how you checked your answer.
# Include at least one concrete project detail, such as a function name,
# file name, map name, test id, or command you ran.
#
# YOUR RESPONSE:
# I did not use GenAI, artificial intelligence, machine learning, or a coding
# assistant for this question because I already understand how prioritized
# sweeping uses a priority queue and predecessor tracking to update high-impact
# states first. For Q5, I implemented PrioritySweepRescuePlanner.run_value_iteration() 
# in mission_planning.py using util.PriorityQueue and threshold theta. 
# I checked my answer by running python3.13 autograder.py -q q5 and passing all tests.
# === END Q5 SELF-REFLECTION ===

class PrioritySweepRescuePlanner(RoundRobinRescuePlanner):
    def __init__(self, mdp, discount=0.9, iterations=100, theta=1e-5):
        self.theta = theta
        super().__init__(mdp, discount, iterations)

    def run_value_iteration(self):
        # get all states first
        states = self.mdp.get_states()

        # record who can transition into whom, so we know which states to recheck later
        predecessors = {state: set() for state in states}
        for state in states:
            # terminal states don't take actions
            if self.mdp.is_terminal(state):
                continue
            for action in self.mdp.get_possible_actions(state):
                for next_state, prob in self.mdp.get_transition_states_and_probs(state, action):
                    # only count real transitions with positive prob
                    if prob > 0:
                        predecessors[next_state].add(state)

        # min-heap under the hood, so pass -diff to pop biggest diff first
        pq = util.PriorityQueue()
        for state in states:
            if self.mdp.is_terminal(state):
                continue
            actions = self.mdp.get_possible_actions(state)
            if actions:
                # see what V(s) becomes under the current values
                newV = max(self.compute_q_value_from_values(state, action) for action in actions)
                # calculate difference
                diff = abs(newV - self.values[state])
                # only push states whose change is big
                if diff > self.theta:
                    pq.push(state, -diff)

        # run iterations updates, popping one high-priority state per step
        for _ in range(self.iterations):
            # break if nothing left worth updating
            if pq.is_empty():
                break
            state = pq.pop()
            if self.mdp.is_terminal(state):
                continue
            actions = self.mdp.get_possible_actions(state)
            if actions:
                # update V(s) in place
                self.values[state] = max(self.compute_q_value_from_values(state, action) for action in actions)
            # look at predecessors of state since their q-values might be affected now
            for pred in predecessors[state]:
                if self.mdp.is_terminal(pred):
                    continue
                pred_actions = self.mdp.get_possible_actions(pred)
                if pred_actions:
                    newV = max(self.compute_q_value_from_values(pred, action) for action in pred_actions)
                    diff = abs(newV - self.values[pred])
                    # if pred's change passes theta, add its priority in the queue
                    if diff > self.theta:
                        pq.update(pred, -diff)

# === Q11 SELF-REFLECTION (0.5 point) ===
# Write at least 25 words below. Aim for 3-5 sentences.
# Say whether you used GenAI, artificial intelligence,
# machine learning, or a coding assistant for this question.
# If yes, name the tool and summarize or copy the prompt(s).
# If no, explain why not.
# Say how you checked your answer.
# Include at least one concrete project detail, such as a function name,
# file name, map name, test id, or command you ran.
#
# YOUR RESPONSE:
# I did not use GenAI, artificial intelligence, machine learning, or a 
# coding assistant for this question because I understand policy evaluation 
# and policy improvement in policy iteration. For Q11, I implemented 
# PolicyIterationRescuePlanner.run_policy_iteration in mission_planning.py
# using self.eval_iterations, self.theta, and self.policy. 
# I checked my answer by running python3.13 autograder.py -q q11 and passing all tests.
# 
# === END Q11 SELF-REFLECTION ===

class PolicyIterationRescuePlanner(RescueValuePlanner):
    def __init__(self, mdp, discount=0.9, iterations=100, eval_iterations=100, theta=1e-6):
        self.eval_iterations = eval_iterations
        self.theta = theta
        self.policy = {}
        super().__init__(mdp, discount, iterations)

    def run_value_iteration(self):
        self.run_policy_iteration()

    def run_policy_iteration(self):
        # 1. Fix a random policy
        self.policy = {}
        for state in self.mdp.get_states():
            if self.mdp.is_terminal(state):
                continue
            actions = self.mdp.get_possible_actions(state)
            if actions:
                self.policy[state] = actions[0]

        # repeat evaluation and improvement until the policy does not change
        for _ in range(self.iterations):
            # 2. policy evaluation: Calculate V under this policy
            for _ in range(self.eval_iterations):
                # stores the updated V
                newV = util.Counter()
                # largest change in V
                delta = 0.0
              
                for state in self.mdp.get_states():
                    # if state is terminal, no action to do
                    if self.mdp.is_terminal(state):
                        newV[state] = 0
                    # store new v-values into a different list
                    else: 
                        # Vk+1(s) = sum s'(T(s,a,s')[R(s,a,s') + gamma(Vk(s'))])
                        # V(s) = Q value of the action chosen by the current policy
                        newV[state] = self.compute_q_value_from_values(state, self.policy[state])
                    delta = max(delta, abs(newV[state] - self.values[state]))
                # update the old V after each iteration
                self.values = newV
                # break if V has converged
                if delta < self.theta:
                    break

            # 3. policy improvement: Calculate Q(s,a) for all action of all states, pick max Q-value to be best action 
            policy = False
            for state in self.mdp.get_states():
                # terminal states have no action, skip them
                if self.mdp.is_terminal(state):
                    continue
                # best action is the action with the largest Q value
                best_action = self.compute_action_from_values(state)
                # if the best action is different from the current policy action, update the policy
                if best_action is not None and best_action != self.policy[state]:
                    self.policy[state] = best_action
                    # the policy changed, so it is not stable yet
                    policy = False

            # 4. stop when no policy changes
            if policy:
                break

    def get_policy(self, state):
        return self.policy.get(state)

    def get_action(self, state):
        return self.get_policy(state)
