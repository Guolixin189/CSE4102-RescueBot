# === Q2 SELF-REFLECTION (0.5 point) ===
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
# assistant for this question because I understood how changing noise affects
# transition reliability. Since We can only change one default parameter, so I 
# decreased noise to 0.1 while keeping discount at 0.9. For Q2, I implemented 
# causeway_settings() in scenario_answers.py to return (0.9, 0.1). I checked my
# answer by running python3.13 autograder.py -q q2 and the result shows that I
# passed q2.
# === END Q2 SELF-REFLECTION ===

def causeway_settings():
    # Return (discount, noise). Change only one from the defaults (0.9, 0.2).
    return (0.9, 0.1)

# === Q3 SELF-REFLECTION (0.5 point) ===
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
# assistant for this question because I understand how discount factor, noise,
# and living reward trade off risk, distance, and terminal outcomes. For Q3,
# I set return values in the form of (discount, noise, living reward) in scenario_answers.py 
# across near_risky_settings, near_cautious_settings, base_risky_settings, base_cautious_settings, 
# and avoid_outcomes_settings. I checked my answer by running python3.13 autograder.py -q q3 and
# inspecting scenario_answers.py.
# === END Q3 SELF-REFLECTION ===

def near_risky_settings():
    # Prefer the close survivor station, taking the risky direct route.
    # (discount, noise, living reward)
    return "NOT POSSIBLE"


def near_cautious_settings():
    # Prefer the close survivor station, avoiding collapse risk.
    # Low discount makes the distant base less valuable
    # High noise makes the risky route dangerous
    # (discount, noise, living reward)
    return (0.3,0.3,-0.04)


def base_risky_settings():
    # Prefer the distant command base, taking the risky direct route.
    # High discount keeps the distant base valuable
    # Zero noise makes the risky direct route safe to take
    # (discount, noise, living reward)
    return (0.9,0.0,-0.04)


def base_cautious_settings():
    # Prefer the distant command base, avoiding collapse risk.
    # High discount keeps the distant base valuable, 
    # High noise makes the risky route dangerous
    # (discount, noise, living reward)
    return (0.9,0.3,-0.04)


def avoid_outcomes_settings():
    # Avoid both positive rescue outcomes and collapse.
    # Positive living reward makes staying in the grid better than exiting
    # Discount 1.0 keeps future living rewards fully valuable
    # zero noise avoids slipping into collapse
    return (1.0,0.0,0.1)


# === Q8 SELF-REFLECTION (0.5 point) ===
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
# assistant for this question because I understand how epsilon, alpha, and
# discount affect exploration/exploitation, learning step size, and convergence 
# in windy training. For Q8, I implemented learning_settings() in
# scenario_answers.py to return (0.5, 0.5, 0.9). I checked my answer by running
# python3.13 rescue.py --map terrain_field --agent q --episodes 60 --graphics and 
# visually checking RescueBot's behavior, and running python3.13 autograder.py -q q8 
# and passing the test.
#
# === END Q8 SELF-REFLECTION ===

def learning_settings():
    # Return (epsilon, alpha, discount) for reliable windy-training learning.
    # epsilon 0.5 to explore more actions 
    # alpha 0.5, each step moves halfway toward the sample
    # discount 0.9, future reward still matters while discount < 1 to converge
    return (0.5, 0.5, 0.9)

# === Q12 SELF-REFLECTION (0.5 point) ===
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
# assistant for this question because I understood that planning on a stale
# map ignores terrain costs while learning from experience finds a safer
# detour around water. For Q12, I implemented stale_map_summary() in
# scenario_answers.py to describe the stale route, learned route, better
# policy, and reasoning. I checked my answer visually by running 
# python3.13 rescue.py --map stale_avenue --agent value --iterations 80 --stale-terrain --graphics,
# python3.13 rescue.py --map stale_avenue --agent q --episodes 120 --graphics, and
# python3.13 rescue.py --compare --graphics, observing that the learned detour achieved 
# a 9.74 return compared to 6.62 for the stale route, and then running python3.13 
# autograder.py -q q12 and passed all tests.
#
# === END Q12 SELF-REFLECTION ===

def stale_map_summary():
    # Return a dictionary with keys:
    # "stale_route", "learned_route", "better_policy", and "why".
    # stale return 6.62, learned return 9.74, learned_route is better policy
    return {
        "stale_route": "direct avenue through water",
        "learned_route": "detour around water",
        "better_policy": "learned",
        "why": "Stored planning ignores terrain costs; the learner samples the true flooded avenue.",
    }
