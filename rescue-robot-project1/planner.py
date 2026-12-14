
from __future__ import annotations
from dataclasses import dataclass, field
from itertools import count
import heapq
import math
import random
from collections import deque
from typing import Callable, Protocol, Any

class RescueObjective(Protocol):
    def initial_state(self): ...
    def is_goal(self, state) -> bool: ...
    def successors(self, state): ...

LAST_SEARCH_STATS = {"expanded": 0}

def reset_search_stats():
    """Reset counters from the most recent graph_search call."""
    LAST_SEARCH_STATS["expanded"] = 0

def get_last_search_stats():
    """Return a copy of the most recent graph_search counters."""
    return dict(LAST_SEARCH_STATS)

@dataclass(order=True)
class SearchNode:
    """A node stored in a search frontier.

    A SearchNode is not the same thing as a mission state. The state is the
    world configuration, while the node also remembers how we reached it.

    priority:
        Used only by PriorityFrontier. UCS uses path cost as priority.
        A* uses path cost + heuristic as priority.
    state:
        The current search state. In real missions this is a MissionState.
    plan:
        The list of actions taken from the start state to this node.
    path_cost:
        The sum of movement costs along the plan so far.
    """
    priority: float
    state: Any = field(compare=False)
    plan: list[str] = field(compare=False, default_factory=list)
    path_cost: float = field(compare=False, default=0)

# === Q1 SELF-REFLECTION (0.5 point) ===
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
# I used Gemini as a coding assistant to help understand how to format tuples 
# in PriorityFrontier and how to implement the delayed dominance check in graph_search. 
# My prompts included asking why we need a counter for the priority queue and how 
# to fix my list append errors in update_records. I checked my answer by running 
# the command python3.13 autograder.py -q q1. This confirmed that my graph_search 
# logic correctly pruned states and that all Q1 tests passed successfully.
# 
# === END Q1 SELF-REFLECTION ===

class StackFrontier:
    """Last-in, first-out frontier used for depth-first planning."""
    def __init__(self):
        self._items = []
        #
        # Hint: a Python list is a good stack. Store it on self so that
        # push, pop, and empty can all use the same container.
        #
        # Example shape:
        #   self._items = ...
        #
        # In an instance method, self means "this particular StackFrontier
        # object." It is how the object remembers its own data.


    def push(self, node: SearchNode):
        self._items.append(node)
        #
        # Hint: for a list-based stack, add new items at the end.

    def pop(self) -> SearchNode:
        return self._items.pop()
        #
        # Hint: DFS needs last-in, first-out behavior. If a list contains
        # [first, second], the next pop should return second.


    def empty(self) -> bool:
        return not self._items
        #
        # Hint: empty containers are falsey in Python, so either
        # len(self._items) == 0 or not self._items can work.


class QueueFrontier:
    """First-in, first-out frontier used for breadth-first planning."""
    def __init__(self):
        self._items = deque()
        #
        # Hint: collections.deque is imported above and is designed for
        # efficient queue operations. A deque supports append(...) on the
        # right side and popleft(...) on the left side.

    def push(self, node: SearchNode):
        self._items.append(node)
        #
        # Hint: for a deque-based queue, append new nodes on the right.

    def pop(self) -> SearchNode:
        return self._items.popleft()
        #
        # Hint: BFS needs first-in, first-out behavior. If a queue receives
        # first and then second, the next pop should return first.

    def empty(self) -> bool:
        return not self._items

class PriorityFrontier:
    """Lowest-priority-first frontier used for cost-sensitive planning."""
    def __init__(self):
        self._items = []
        self._counter = count()
        #
        # Hint: heapq is imported above. It operates on a normal Python list.
        # You will also want count(), imported from itertools, so ties between
        # equal priorities are popped in insertion order.
        #
        # Why a counter? If two nodes have the same priority, Python should not
        # try to compare their states or plans. Store heap entries like:
        #   (priority, tie_break_number, node)


    def push(self, node: SearchNode):
        heapq.heappush(self._items,(node.priority,next(self._counter),node))
        # Hint: heapq.heappush(heap_list, item) inserts one item while keeping
        # the smallest item ready to pop. The first tuple element should be
        # node.priority.

    def pop(self) -> SearchNode:
        return heapq.heappop(self._items)[2]
        # Hint: heapq.heappop(...) returns the whole tuple you pushed. Return
        # only the SearchNode part, not the priority or counter.


    def empty(self) -> bool:
        return not self._items


def state_key(state):
    """Return the mission-progress part of a state.

    MissionState contains battery. A state with the same robot location and the
    same remaining targets but *less* battery is worse than one with more battery.
    Use this key to avoid wasteful cycles such as E,W,E,W that only drain energy.

    For non-mission toy states used by the autograder, returning the state itself
    is fine.
    """
    if hasattr(state, "robot") and hasattr(state, "remaining"):
        return (state.robot, state.remaining)
    return state

def battery_level(state):
    """Return state.battery when present; otherwise return None."""
    return getattr(state, "battery", None)

def is_dominated(records, path_cost, battery):
    """Optional helper for graph_search.

    records is intended to be a list of pairs:
        [(old_path_cost, old_battery_level), ...]

    A new state is dominated when an old record for the same state_key is at
    least as good in every relevant way:

    - old_path_cost <= new path_cost
    - old_battery_level >= new battery, for mission states with battery

    If battery is None, the autograder is probably using a simple toy state
    rather than a MissionState. In that case, cost alone is enough.

    You may use this helper, rename it, or implement the same logic directly
    inside graph_search.
    """
    for old_path_cost, old_battery_level in records:
        if battery is None:
            if old_path_cost <= path_cost:
                return True
        else:
            if old_battery_level >= battery and old_path_cost <= path_cost:
                return True
    return False
    

def update_records(records, path_cost, battery):
    """Optional helper for graph_search.

    After deciding that a new state is worth keeping, update the list of best
    records for this state_key.

    Good practice:
    - remove old records that are now dominated by the new one
    - then append the new (path_cost, battery) pair

    This keeps reached from growing with clearly worse versions of the same
    mission-progress state.
    """
    result_records = []
    newState = [(path_cost,battery)]

    for old_path_cost, old_battery_level in records:
        if not is_dominated(newState, old_path_cost, old_battery_level):
            result_records.append((old_path_cost, old_battery_level))

    result_records.append((path_cost,battery))

    return result_records


        

def graph_search(objective: RescueObjective, frontier, priority_fn: Callable[[SearchNode], float] | None = None) -> list[str]:
    """Generic graph search.

    The objective supplies states and transitions. The frontier determines the
    search strategy. The function returns a list of actions such as ["E", "E", "S"].

    Important for this project: do not treat two MissionState objects as equally
    useful just because they are different Python objects. If they have the same
    robot location and same remaining targets, the one with less battery is
    dominated and should usually be ignored.
    """
    #
    # Suggested structure:
    #
    # 1. Ask the objective for the start state:
    #       start = objective.initial_state()
    reset_search_stats()
    start_state = objective.initial_state()
    #
    # 2. Wrap the start state in a SearchNode. At the start, the plan is []
    #    and path_cost is 0.
    start_node = SearchNode(priority=0.0, state=start_state, plan = [], path_cost = 0.0)
    #
    # 3. If priority_fn is not None, compute the start node's priority before
    #    pushing it. This matters for UCS and A*.
    if priority_fn is not None:
        start_node.priority = priority_fn(start_node)
    # 4. Push the start node into the frontier.
    frontier.push(start_node)
    #
    # 5. Create a reached dictionary. A useful shape is:
    #       reached[state_key(state)] = [(path_cost, battery_level), ...]
    reached = {}
    start_key = state_key(start_state)
    start_battery = battery_level(start_state)
    reached[start_key] = [(start_node.path_cost,start_battery)]
    #    Why a list of records? With battery, there may be more than one
    #    non-dominated way to reach the same location and remaining targets.
    #
    # 6. While the frontier is not empty:
    #       node = frontier.pop()
    while not frontier.empty():
        node = frontier.pop()
    #    If this node has become dominated by a better route since it was
    #    inserted, skip it.
        node_key = state_key(node.state)
        node_battery = battery_level(node.state)
        current_records = reached.get(node_key,[])

        if (node.path_cost, node_battery) not in current_records:
            continue
        
    #
    # 7. Check for the goal after popping:
    #       if objective.is_goal(node.state): return node.plan
        if objective.is_goal(node.state):
            return node.plan
    # 8. Otherwise expand the node:
    #       LAST_SEARCH_STATS["expanded"] += 1
    #       for transition in objective.successors(node.state):
    
        LAST_SEARCH_STATS["expanded"] += 1
        
        for transition in objective.successors(node.state):
    #    A node is counted as expanded when you call objective.successors(...)
    #    on it. Goal nodes and skipped dominated nodes should not count as
    #    expanded.
    #
    #    Each transition has:
    #       transition.action
    #       transition.next_state
    #       transition.cost
    # 9. Create a child SearchNode:
    #       child plan = node.plan + [transition.action]
    #       child path_cost = node.path_cost + transition.cost
            child_state = transition.next_state
            child_plan = node.plan + [transition.action]
            child_path_cost = node.path_cost + transition.cost
            child_node = SearchNode(priority=0.0, state=child_state, plan=child_plan, path_cost=child_path_cost)
    #
    # 10. If priority_fn is provided, use it to set child.priority. If no
    #     priority_fn is provided, the priority can stay 0 because stacks and
    #     queues ignore it.
            if priority_fn is not None:
                child_node.priority = priority_fn(child_node)
    #
    # 11. Use state_key(child.state), battery_level(child.state), and your
    #     dominance logic to decide whether to skip or keep the child.
            child_key = state_key(child_state)
            child_battery = battery_level(child_state)
            records = reached.get(child_key,[])

    # 12. If kept, update reached and push the child into the frontier.
            if not is_dominated(records,child_path_cost,child_battery):
                reached[child_key] = update_records(records, child_path_cost, child_battery)
                frontier.push(child_node)
    # If the loop ends without finding a goal, raise ValueError.
    raise ValueError("No goal found")

def depth_first_plan(objective: RescueObjective) -> list[str]:
    # === Q2 SELF-REFLECTION (0.5 point) ===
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
    # I asked Gemini to check for syntax errors, and it found my call
    # of self.mission.recharge_after_entering to be wrong, 
    # I originally called self.recharge_after_entering.
    # I also asked Gemini how to use set subtraction for the frozenset and it 
    # told me to just use the - operator. 
    # To check my answer, I ran the command python3.13 autograder.py -q q2 and confirmed 
    # that my BFS and DFS successfully navigated test maps like tiny_rescue.
    # === END Q2 SELF-REFLECTION ===
    #
    # call graph_search with a StackFrontier
    return graph_search(objective, StackFrontier(), priority_fn=None)


def breadth_first_plan(objective: RescueObjective) -> list[str]:
    # call graph_search with a QueueFrontier
    return graph_search(objective, QueueFrontier(), priority_fn=None)


def uniform_cost_plan(objective: RescueObjective) -> list[str]:
    # === Q3 SELF-REFLECTION (0.5 point) ===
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
    # I did not use GenAI for this question because I already understood the core
    # concept of uniform-cost search. I knew that UCS simply picks the path with
    # the least cumulative cost, so I just needed a function path_cost_priority that returns 
    # node.path_cost as my priority function. I checked my answer by running the command 
    # python3.13 autograder.py -q q3, which confirmed that my uniform_cost_plan successfully 
    # navigated the battery_challenge map.
    # === END Q3 SELF-REFLECTION ===
    #
    # call graph_search with a PriorityFrontier and path-cost priority
    def path_cost_priority(node : SearchNode) -> float:
        return node.path_cost
    return graph_search(objective, PriorityFrontier(), priority_fn = path_cost_priority)

    

def astar_plan(objective: RescueObjective, heuristic: Callable[[Any, RescueObjective], float]) -> list[str]:
    # === Q4 SELF-REFLECTION (0.5 point) ===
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
    # I used Gemini to check my code and it said I should use heuristic(node.state, objective) 
    # instead of distance_to_target_heuristic(node.state, objective) because This ensures my 
    # astar_plan function remains flexible enough to accept different heuristic rules.
    # I checked my work by running python3.13 autograder.py -q q4 and ensuring the tests
    # passed successfully.
    # 
    # === END Q4 SELF-REFLECTION ===
    # call graph_search with path_cost + heuristic
    def path_cost_priority(node : SearchNode) -> float:
        return node.path_cost + heuristic(node.state, objective)

    return graph_search(objective, PriorityFrontier(), priority_fn = path_cost_priority)



class GreedyRescuePlanner:
    """Repeatedly plan to one target chosen by a heuristic scoring rule."""

    def __init__(self, heuristic):
        self.heuristic = heuristic

    def plan(self, objective) -> list[str]:
        # repeatedly choose and complete a remaining target until done.
        # This intentionally differs from older grid projects: objectives expose
        # labeled rescue targets and battery-aware MissionState objects.

        plan = []
        current_state = objective.initial_state()

        while len(current_state.remaining) > 0:
            best_label = None
            lowest_score = float('inf')

            # Traverse through all remaining survivors, rescue the one with the highest priority (lowest score)
            for label in current_state.remaining:
                score = self.heuristic(current_state, label, objective)
                if score < lowest_score:
                    lowest_score = score
                    best_label = label
            
            # for this selected target, create a separate objective
            current_target_task = _SingleLegObjective(objective, current_state, best_label)

            # calculate manhattan distance from the robot to the target location
            def manhattan_distance(state, objective):
                return float(state.robot.manhattan_to(objective.target_location))

            # use A* search to find the best path from the robot to the target using mahattan distance as heuristic function
            actions = astar_plan(current_target_task, manhattan_distance)
            
            # final list of all actions
            for action in actions:
                plan.append(action)
            
            # update robot's state, ensuring correct location, battery, and remaining target before saving next survivor
            for action in actions:
                legal_moves = objective.successors(current_state)
                for transition in legal_moves:
                    if transition.action == action:
                        current_state = transition.next_state
                        break

        return plan
            
            


class SimulatedAnnealingRescuePlanner:
    """Use local search to improve the order of multi-survivor rescue targets."""

    def __init__(self, seed: int = 0, iterations: int = 1000,
                 initial_temperature: float = 20.0, cooling_rate: float = 0.995):
        self.seed = seed
        self.iterations = iterations
        self.initial_temperature = initial_temperature
        self.cooling_rate = cooling_rate

    def plan(self, objective) -> list[str]:
        # === Q8 SELF-REFLECTION (0.5 point) ===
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
        # I used Gemini to help understand the step-by-step logic of the SimulatedAnnealingRescuePlanner. 
        # My prompts asked how to use uniform_cost_plan within the evaluation_helper to calculate the total cost of a specific rescue order, 
        # and why the algorithm needs to sometimes accept worse solutions. 
        # Gemini explained how the math.exp formula acts as a temperature-based probability that allows the algorithm to escape local maxima. 
        # I checked my implementation by running the command python3.13 autograder.py -q q8 to ensure the local search worked perfectly.
        # === END Q8 SELF-REFLECTION ===
        #
        # optimize the order in which remaining survivors are rescued.
        #
        # Suggested approach:
        # 1. Represent a local-search state as a tuple of survivor labels, e.g.
        #       ("S2", "S4", "S1", "S3")
        # Use random.Random(self.seed) instead of the global random module so
        #    planner is deterministic
        randomSeed = random.Random(self.seed)
        initialState = objective.initial_state()

        if not initialState.remaining:
            return []
        
        current_order = list(initialState.remaining)

        # 2. Write an evaluation helper that converts an order into an actual
        #    action plan. For each label in the order, plan one leg from the
        #    current MissionState to that survivor. The _SingleLegObjective
        #    below is designed for that. Use uniform_cost_plan for each leg.
        def evaluation_helper(order):
            total_actions = []
            total_cost = 0.0
            state = objective.initial_state()

            for label in order:
                leg_objective = _SingleLegObjective(objective, state, label)

        # Use uniform_cost_plan for each leg.
                actions = uniform_cost_plan(leg_objective)

        # 3. If a leg is impossible, treat that order as having infinite cost.
                if actions is None:
                    return float('inf'),[]
                    
                total_actions.extend(actions)

        #record total cost of the path and the path itself
                for action in actions:
                    for transition in objective.successors(state):
                        if transition.action == action:
                            total_cost += transition.cost
                            state = transition.next_state
                            break
                            
            return total_cost, total_actions

        # evaluate the path recorded
        current_cost, current_actions = evaluation_helper(current_order)
        
        best_order = current_order[:]
        best_cost = current_cost
        best_actions = current_actions
        
        # initial temperature 
        temperature = self.initial_temperature
    
        # 5. Use simulated annealing: always accept a better order, and sometimes
        #    accept a worse order with probability based on temperature:
        #       math.exp(-(new_cost - old_cost) / temperature)
        for _ in range(self.iterations):
            if temperature <= 1e-8:
                break
                
            # generate neighboring order by swapping two labels
            neighbor_order = current_order[:]
            if len(neighbor_order) > 1:
                i, j = randomSeed.sample(range(len(neighbor_order)), 2)
                neighbor_order[i], neighbor_order[j] = neighbor_order[j], neighbor_order[i]
            
            neighbor_cost, neighbor_actions = evaluation_helper(neighbor_order)
            
            # accept better orders unconditionally
            if neighbor_cost < current_cost:
                current_order = neighbor_order
                current_cost = neighbor_cost
                current_actions = neighbor_actions
                
                # track the best order
                if current_cost < best_cost:
                    best_cost = current_cost
                    best_actions = current_actions
            else:
                # accept worse orders with a probability based on temperature
                probability = math.exp(-(neighbor_cost - current_cost) / temperature)
                if randomSeed.random() < probability:
                    current_order = neighbor_order
                    current_cost = neighbor_cost
                    current_actions = neighbor_actions
            
            # Decrease temperature
            temperature *= self.cooling_rate

        # 7. Return the action list for the best order found
        return best_actions

class _SingleLegObjective:
    """Adapter for planning from a current state to one target label."""

    def __init__(self, parent, start_state, label):
        self.parent = parent
        self._start_state = start_state
        self.label = label
        self.target_location = parent.locations[label]

    def initial_state(self):
        return self._start_state

    def is_goal(self, state):
        return state.robot == self.target_location

    def successors(self, state):
        return self.parent.successors(state)
