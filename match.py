import datetime


class Match:
    def __init__(self, home: str, away: str, stadium: str, match_id: int, time_stamp: datetime):
        """
        Create a Match object for an individual game

        Args:
            home: str, name of home team
            away: str, name of away team
            stadium: str, name of home team's stadium
            match_id: int
            time_stamp: datetime, datetime object of kickoff time
        """
        self.id = match_id
        self.home = home
        self.away = away
        self.stadium = stadium
        self.time_stamp = time_stamp

        # duration_delta is updated when a match is determined to be viable and is equal to the seconds from the time
        # the last match started and when this match begins
        self.duration_delta: int = 0

    def __str__(self) -> str:
        return f"*{self.time_stamp} : {self.away} at {self.home} - {self.stadium}*"
