import datetime
from match import Match


class Plan:
    def __init__(self, team_dict: {str: int}, travel_dict: {frozenset[str]: int}, starting_match: Match = None):
        """
        A plan object containing properties such as list of matches, duration in seconds from start of first match to
        kickoff of last match, a unique team count and a dictionary containing teams seen and number of times seen

        Args:
            starting_match: Match, optional starting match object
        """
        self.plan: [Match] = []
        self.duration = 0
        self.unique_count = 0
        self.travel_times = travel_dict

        self.teams_seen = team_dict
        self.teams_to_see = len(self.teams_seen.keys())

        # If there is a starting match, add it into the plan
        if starting_match:
            self.add_match(starting_match)

    def add_match(self, match: Match):
        """
        Adds a match to the plan variable which is a list of Match objects

        Args:
            match: Match, the next match to be added
        """
        # The given match would have passed the validation already so this is just a check to see if plan is empty
        # if len(self.plan) == 0:
        # Append the match to the end of the plan list
        self.plan.append(match)
        self.duration += match.duration_delta
        for team in [match.home, match.away]:
            if self.teams_seen[team] == 0:
                self.unique_count += 1
            self.teams_seen[team] += 1

    def validate_next_match(self, next_match: Match) -> int:
        """
        Given a proposed next match, determine whether it is a viable addition to the plan by checking the travel time
        to it and if it adds unique teams

        Args:
            next_match: Match, a match that is proposed to being added to the plan

        Return:
            int: if the next match is viable, return the travel time (time between the last match start time and next
            match start time in seconds) otherwise return 0
        """
        # Get the time in seconds between the last and next match's start times
        # travel_seconds will be 0 if not reachable, otherwise a value > 0
        travel_seconds = self._validate_travel_time(next_match)

        # If travel_seconds and the result of validating the next teams seen are truthy, return travel seconds
        if bool(travel_seconds) and self._validate_teams_seen(next_match):
            return travel_seconds
        return 0

    def _validate_travel_time(self, next_match: Match) -> int:
        """
        Given a prospective match, determine whether that match is reachable from the last match in the plan

        Args:
            next_match: Match, the match that is being proposed to add to the plan

        Returns:
            int, either duration in seconds from the start of the last match to the start of the next, indicating that
            this match is a viable and reachable option, or 0 indicating it is not reachable
        """
        # If there are already matches in the plan, this next one needs to be verified
        if len(self.plan):
            # Get the last match from the plan and set up points A and B to call the travel time between them
            last_match = self.plan[-1]
            point_a = last_match.stadium
            point_b = next_match.stadium

            travel_seconds = self.travel_times[frozenset([point_a, point_b])]

            # Create the timedelta objects for the durations of travel and game and sum together in seconds
            travel_duration = datetime.timedelta(seconds=int(travel_seconds))
            # Assume that a game duration is 2.5 hours
            game_duration = datetime.timedelta(hours=2, minutes=30)
            # Total travel is the time to travel from one stadium to the next and the time the first game takes
            total_travel = travel_duration + game_duration

            # Calculate the latest arrival time for the next match
            latest_arrival = last_match.time_stamp + total_travel

            # TODO: the problem is that if a game is not reachable, the ret_time is negative but will return positive
            # ^Resolved: handle the check in the find_combinations function

            # If latest arrival is earlier than the next match start time, return the time difference in seconds between
            # the next match start time and the last match's start time
            if latest_arrival < next_match.time_stamp:
                return (next_match.time_stamp - last_match.time_stamp).total_seconds()
            # If is later than the proposed match's start time, return 0
            else:
                return 0

        # Otherwise, there are no other matches in the plan and it can be added
        else:
            return 1

    def _validate_teams_seen(self, next_match: Match) -> bool:
        """
        Given a proposed next match to add to the plan, validate that the teams playing in this match add to the unique
        team count

        Args:
            next_match: Match, the next match that is being proposed to add to the plan

        Return:
            bool, True if the proposed match adds at least one new team to the unique count, otherwise False
        """
        count = 0
        for team in [next_match.home, next_match.away]:
            # im going to create teams seen as a dict with every team in it and value of 0, this would allow checking
            # things like champions league or domestic cup competitions and weeding out non japanese teams

            # If the value for the given team is 0, they are not part of the schedule yet, increment count by 1
            if self.teams_seen[team] == 0:
                count += 1
            # If count represents the count of unique teams being added, we only care if at least 1 team is new
        return count > 0

    def remove_last_match(self):
        """
        Remove the last match from the plan
        """
        # Pop the last match from the plan list
        last_match = self.plan.pop()
        # Subtract the time accounted for this game from the total duration
        self.duration -= last_match.duration_delta
        # Update the unique team count from removing these teams
        for team in [last_match.home, last_match.away]:
            self.teams_seen[team] -= 1
            if self.teams_seen[team] == 0:
                self.unique_count -= 1
