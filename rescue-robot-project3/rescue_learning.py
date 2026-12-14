from __future__ import annotations

import random

import util
from feature_extractors import IdentityExtractor, SimpleExtractor
from learning_agents import ReinforcementAgent


# === Q6 SELF-REFLECTION (0.5 point) ===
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
# assistant for this question because I understand how to look up Q-values,
# compute V-value from maximum Q-values, and break ties randomly when there are
# multiple optimal actions to select from. For Q6, I implemented
# TabularRescueLearner.get_q_value, compute_value_from_q_values(), and
# compute_action_from_q_values() in rescue_learning.py using get_legal_actions().
# I checked my answer by running autograder.py -q q6 and passing all tests.
#
# === END Q6 SELF-REFLECTION ===

class TabularRescueLearner(ReinforcementAgent):
    def __init__(self, **args):
        super().__init__(**args)
        self.q_values = util.Counter()

    def get_q_value(self, state, action):
        # return current Q(s,a)
        return self.q_values[(state, action)]

    def compute_value_from_q_values(self, state):
        # extract all legal actions for the state
        actions = self.get_legal_actions(state)
        # return 0 if no leagl actions
        if not actions:
            return 0.0
        # list to store all q-values for the state
        q = []
        for action in actions:
            q.append(self.get_q_value(state,action))
        # V(s) = max Q(s,a)
        return max(q)

    def compute_action_from_q_values(self, state):
        # extract all legal actions for the state
        actions = self.get_legal_actions(state)
        # return None if no leagl actions
        if not actions:
            return None
        # initialize bestAction to store all optimal actions
        bestAction = []
        maxQ = float('-inf')
        for action in actions:
            temp = self.get_q_value(state,action)
            # compare q-values and find max Q(s,a) and argmax Q(s,a)
            if temp > maxQ:
                maxQ = temp
                bestAction = [action]
            # if multiple best actions, store them all into list
            elif temp == maxQ:
                bestAction.append(action)
        # PI(s) = argmax Q(s,a), break ties randomly
        return random.choice(bestAction)

    # === Q7 SELF-REFLECTION (0.5 point) ===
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
    # coding assistant for this question because I understand epsilon-greedy
    # exploration and exploitation, and the Q-learning update rule. For Q7,
    # I implemented TabularRescueLearner.get_action() and update() in
    # rescue_learning.py using self.epsilon, self.alpha, and self.discount. I
    # checked my answer by running python3.13 autograder.py -q q7 and passing 
    # all tests. 
    # === END Q7 SELF-REFLECTION ===

    def get_action(self, state):
        # get all legal actions of the state
        legalActions = self.get_legal_actions(state)
        # return None if no lgeal actions
        if not legalActions:
            return None
        # for a small probability (epsilon), do a random action
        if random.random() < self.epsilon:
            return random.choice(legalActions)
        # for 1-(epsilon) probability, return best action
        return self.get_policy(state)

    def update(self, state, action, next_state, reward):
        # sample = r + gamma maxQ(s',a') 
        sample = reward + self.discount*(self.get_value(next_state))
        # get Q(s,a)
        q_value = self.get_q_value(state,action)
        # diff = sample - Q(s,a)
        diff = sample - q_value
        # Q(s,a) = Q(s,a) + alpha[diff]
        newQ = q_value + self.alpha*diff
        # update Q(s,a) in q_values
        self.q_values[(state,action)] = newQ

    def get_policy(self, state):
        return self.compute_action_from_q_values(state)

    def get_value(self, state):
        return self.compute_value_from_q_values(state)


# === Q9 SELF-REFLECTION (0.5 point) ===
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
# assistant for this question because I understand that FieldRescueLearner reuses 
# the Q6 update and Q7 epsilon-greedy behavior from rescue_learning.py. For Q9,
# I reviewed FieldRescueLearner in rescue_learning.py and its __init__ defaults 
# (epsilon=0.3, alpha=0.5,discount=0.9). I checked my answer by running python3.13
# autograder.py -q q9 and passing the test.
# 
# === END Q9 SELF-REFLECTION ===

class FieldRescueLearner(TabularRescueLearner):
    def __init__(self, epsilon=0.3, alpha=0.5, discount=0.9, **args):
        super().__init__(epsilon=epsilon, alpha=alpha, discount=discount, **args)


# === Q10 SELF-REFLECTION (0.5 point) ===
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
# assistant for this question because I understand how approximate Q-learning
# represents Q-values as a weighted sum of features and updates feature weights
# from TD error. For Q10, I implemented FeatureRescueLearner.get_q_value() and 
# update() in rescue_learning.py using self.feat_extractor.get_features(), self.weights, 
# self.alpha, and self.discount. I checked my answer by running python3.13 autograder.py -q q10
# and inspecting rescue_learning.py, all tests passed.
# === END Q10 SELF-REFLECTION ===

class FeatureRescueLearner(TabularRescueLearner):
    def __init__(self, extractor="SimpleExtractor", mdp=None, **args):
        super().__init__(**args)
        if extractor == "IdentityExtractor":
            self.feat_extractor = IdentityExtractor(mdp)
        elif extractor == "SimpleExtractor":
            self.feat_extractor = SimpleExtractor(mdp)
        else:
            self.feat_extractor = extractor
        self.weights = util.Counter()

    def get_weights(self):
        return self.weights

    def get_q_value(self, state, action):
        # initialize q-value to be 0
        q_value = 0.0
        # get feature and its values f(s,a)
        feature = self.feat_extractor.get_features(state, action)
        for f, v in feature.items():
            # Q(s,a) = w1f1(s,a) + w2f2(s,a) + ...
            q_value += self.weights[f] * v
        return q_value


    def update(self, state, action, next_state, reward):
        # diff = [r + gamma maxQ(s',a')] - Q(s,a)
        diff = (reward + self.discount*(self.get_value(next_state))) - self.get_q_value(state, action)
        # get f(s,a)
        feature = self.feat_extractor.get_features(state, action)
        for f, v in feature.items():
             # w = w + alpha * diff * f(s,a)
            self.weights[f] = self.weights[f] + self.alpha*diff*v

