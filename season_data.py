from match import Match


class SeasonData:
    def __init__(self, schedule, team_dict, travel_dict):
        self.schedule: [[Match]] = schedule
        self.unique_teams: {str: int} = team_dict
        self.travel_times: {frozenset[str]: int} = travel_dict
