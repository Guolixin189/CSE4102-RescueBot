
from __future__ import annotations
from rescue_core.mission import MissionMap, MissionState, Transition

class ReachTargetObjective:
    """Reach one labeled target in a mission map.

    Q2 uses this objective before BFS or DFS can do anything useful. If a Q2
    test fails with a MissionState/Transition/successors error, start here
    before debugging your frontier code in planner.py.
    """

    def __init__(self, mission: MissionMap, target_label: str):
        self.mission = mission
        self.target_label = target_label
        locations = mission.target_locations([target_label])
        self.target_location = locations[target_label]

    def initial_state(self) -> MissionState:
        return MissionState(
            robot = self.mission.start,
            remaining = frozenset([self.target_label]),
            battery = self.mission.initial_battery
        )
        # Return a MissionState with three fields:
        #   1. robot: the starting grid location, self.mission.start
        #   2. remaining: a frozenset containing self.target_label
        #   3. battery: the starting battery, self.mission.initial_battery
        

    def is_goal(self, state: MissionState) -> bool:
        return state.robot == self.target_location
        # The single-target mission is done when the robot's location equals
        # self.target_location.

    def successors(self, state: MissionState) -> list[Transition]:
        # start with an empty list
        transitions = []

        # for each legal neighbor, subtract movement_cost from state.battery
        for action, next_location, movement_cost in self.mission.legal_neighbors(state.robot):
            new_battery = state.battery - movement_cost
        
        # skip the move if the battery would become negative
            if new_battery < 0:
                continue
        # apply recharge_after_entering after paying the entry cost
            new_battery = self.mission.recharge_after_entering(next_location, new_battery)
        #keep remaining as a frozenset; if next_location is the target,
        #     remove self.target_label from it
            new_remaining = state.remaining
            if next_location == self.target_location:
                new_remaining = state.remaining - frozenset([self.target_label])
        # build next_state = MissionState(next_location, remaining, new_battery)
            next_state = MissionState(
                robot = next_location,
                remaining = new_remaining,
                battery = new_battery
            )
        # append Transition(action, next_state, movement_cost)
            transitions.append(Transition(action, next_state, movement_cost))
        return transitions

        # Return one Transition for each legal move the robot can afford.
        #
        # Useful API calls:
        #   self.mission.legal_neighbors(state.robot)
        #       yields (action, next_location, movement_cost)
        #   self.mission.recharge_after_entering(next_location, battery)
        #       refills the battery if next_location is a charging station
        #
        # Suggested structure:
        #   - start with an empty list
        #   - for each legal neighbor, subtract movement_cost from state.battery
        #   - skip the move if the battery would become negative
        #   - apply recharge_after_entering after paying the entry cost
        #   - keep remaining as a frozenset; if next_location is the target,
        #     remove self.target_label from it
        #   - build next_state = MissionState(next_location, remaining, new_battery)
        #   - append Transition(action, next_state, movement_cost)

# === Q5 SELF-REFLECTION (0.5 point) ===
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
# I used Gemini to explain the key difference between saving one survivor versus multiple survivors. 
# It helped me understand that multiple target rescuing only terminates when there are no targets left (len(state.remaining) == 0). 
# Thus, I needed to use a for loop in successors to traverse through state.remaining and check off visited locations. 
# I verified my code by running python3.13 autograder.py -q q5 to ensure all targets were successfully inspected.
# === END Q5 SELF-REFLECTION ===

class InspectLocationsObjective:
    """Visit a set of labeled inspection beacons, in any order."""

    def __init__(self, mission: MissionMap, labels: list[str] | tuple[str, ...] | None = None):
        self.mission = mission
        self.labels = tuple(labels) if labels is not None else tuple(sorted(mission.beacons))
        self.locations = mission.target_locations(self.labels)

    def initial_state(self) -> MissionState:
        # for Q5:
        remaining_targets = set()
        for label in self.labels:
            if self.locations[label] != self.mission.start:
                remaining_targets.add(label)

        return MissionState(
            robot = self.mission.start,
            remaining = frozenset(remaining_targets),
            battery = self.mission.initial_battery
        )
        # Start at self.mission.start with self.mission.initial_battery.
        # The remaining field should be a frozenset of labels that still need
        # to be inspected. If the robot starts on one of those locations, that
        # label is already complete and should not be included.

    def is_goal(self, state: MissionState) -> bool:
        return len(state.remaining) == 0
        # for Q5:
        # The objective is complete when there are no labels left in
        # state.remaining.

    def successors(self, state: MissionState) -> list[Transition]:
        # for Q5:
        # start with an empty list
        transitions = []

        # for each legal neighbor, subtract movement_cost from state.battery
        for action, next_location, movement_cost in self.mission.legal_neighbors(state.robot):
            new_battery = state.battery - movement_cost
        
        # skip the move if the battery would become negative
            if new_battery < 0:
                continue
        # apply recharge_after_entering after paying the entry cost
            new_battery = self.mission.recharge_after_entering(next_location, new_battery)
        #keep remaining as a frozenset; if next_location is the target,
        # remove self.target_label from it
            new_remaining = set(state.remaining)
            for label in state.remaining:
                if self.locations[label] == next_location:
                    new_remaining.remove(label)
        # build next_state = MissionState(next_location, remaining, new_battery)
            next_state = MissionState(
                robot = next_location,
                remaining = frozenset(new_remaining),
                battery = new_battery
            )
        # append Transition(action, next_state, movement_cost)
            transitions.append(Transition(action, next_state, movement_cost))

        return transitions
        # This is similar to ReachTargetObjective.successors, but after moving
        # you must also update state.remaining. If next_location matches the
        # location of a remaining beacon label, remove that label in the next
        # MissionState. Keep using legal_neighbors, recharge_after_entering,
        # MissionState, and Transition.

class RescueAllSurvivorsObjective:
    """Reach all survivors, in any order, before the battery runs out.

    Important: implement this before running Q6. The Q6 rescue-all heuristic
    tests need this objective so they can generate legal rescue-all states and
    transitions. Q7 and Q8 reuse the same objective for multi-survivor planners.
    """

    def __init__(self, mission: MissionMap):
        self.mission = mission
        self.labels = tuple(sorted(mission.survivors))
        self.locations = mission.target_locations(self.labels)

    def initial_state(self) -> MissionState:
        # before Q6:
        # Start at self.mission.start with self.mission.initial_battery.
        # The remaining field should be a frozenset of survivor labels that
        # still need rescue. If the robot starts on a survivor location, that
        # survivor is already rescued and should not be included.
        remaining_targets = set()
        for label in self.labels:
            if self.locations[label] != self.mission.start:
                remaining_targets.add(label)

        return MissionState(
            robot = self.mission.start,
            remaining = frozenset(remaining_targets),
            battery = self.mission.initial_battery
        )

    def is_goal(self, state: MissionState) -> bool:
        return len(state.remaining) == 0
        # The rescue-all mission is complete when state.remaining is empty.

    def successors(self, state: MissionState) -> list[Transition]:
        transitions = []

        # for each legal neighbor, subtract movement_cost from state.battery
        for action, next_location, movement_cost in self.mission.legal_neighbors(state.robot):
            new_battery = state.battery - movement_cost
        
        # skip the move if the battery would become negative
            if new_battery < 0:
                continue
        # apply recharge_after_entering after paying the entry cost
            new_battery = self.mission.recharge_after_entering(next_location, new_battery)
        #keep remaining as a frozenset; if next_location is the target,
        # remove self.target_label from it
            new_remaining = set(state.remaining)
            for label in state.remaining:
                if self.locations[label] == next_location:
                    new_remaining.remove(label)
        # build next_state = MissionState(next_location, remaining, new_battery)
            next_state = MissionState(
                robot = next_location,
                remaining = frozenset(new_remaining),
                battery = new_battery
            )
        # append Transition(action, next_state, movement_cost)
            transitions.append(Transition(action, next_state, movement_cost))

        return transitions
        # This has the same shape as InspectLocationsObjective.successors.
        # Generate legal battery-feasible moves with legal_neighbors and
        # recharge_after_entering. Then remove any remaining survivor label
        # whose location equals next_location before creating the next
        # MissionState and Transition.

# === Q7 SELF-REFLECTION (0.5 point) ===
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
# I used Gemini to ask how to make the algorithm ignore the global optimal path 
# and instead rescue the nearest person first, then re-evaluate the next target from the new state. 
# Gemini told me to use the _SingleLegObjective adapter to change the is_goal condition so that the 
# search stops as soon as it reaches the designated person. 
# This helped me understand the difference between the greedy search logic and A*, realizing that 
# while the target selection is greedy, finding the actual route to that target still uses A* search. 
# I verified my logic by running python3.13 autograder.py -q q7 to make sure the planner worked correctly.
#
# === END Q7 SELF-REFLECTION ===
