import datetime
from match import Match
from season_data import SeasonData
import requests
import json
from travel_time_sim import travel_simulated_times
from api_keys import ROUTES_API_KEY, SOCCER_API_KEY


def convert_unix(unix_time: str) -> datetime:
    """
    Given a Unix timestamp string, convert it into a datetime object

    Args:
        unix_time: str, string value of a Unix time stamp

    Returns:
        datetime, datetime object of the provided timestamp
    """
    return datetime.datetime.fromtimestamp(int(unix_time))


def create_season_data(league_id: int, sim_mode: bool = False) -> SeasonData:
    """
    Create the Season Data object for the selected league id

    Args:
        league_id: int, the id value associated with the desired league
        sim_mode: bool, to save on making API requests, there is a file with sample data to use instead

    Return:
        SeasonData: object containing the attributes schedule, unique_teams and travel_times
    """
    # Dictionary will automatically sort the keys by time so the keys are datetime objects and values are Match lists
    schedule: {datetime: [Match]} = {}

    # Dictionary of unique teams seen, value will be the count of times a team has been seen
    unique_teams = {}

    # Set of stadiums
    stadiums = set()

    # TODO: Make the season parameter in the query dynamic
    # API request to get the 2025 season information for a provided league ID
    url = "https://api-football-v1.p.rapidapi.com/v3/fixtures"
    querystring = {"league": str(league_id), "season": "2025"}
    headers = {
        "x-rapidapi-key": SOCCER_API_KEY,
        "x-rapidapi-host": "api-football-v1.p.rapidapi.com"
    }

    # TODO: Add a try except block around making the request
    # To save on making excessive API requests, some hard coded data is available in a file as a sample
    if sim_mode:
        with open('jleague_2025_raw_response.json', 'r') as f:
            response = json.load(f)['response']
    else:
        response = requests.get(url, headers=headers, params=querystring).json()['response']

    for game in response:
        # For every game in the schedule, get the ID, home and away teams, stadium name, country and time stamp

        # ID is mostly helpful for being able to look through the json file to find bugs/errors
        id = game['fixture']['id']
        home = game['teams']['home']['name']
        away = game['teams']['away']['name']

        # Stadium and country will be concatenated to help the distance matrix api find them easier
        stadium = game['fixture']['venue']['name']
        city = game['fixture']['venue']['city']
        country = game['league']['country']

        # The timestamp in the response is in Unix and needs to be converted to a datetime object
        timestamp = convert_unix(game['fixture']['timestamp'])

        # Create a match object with the provided data from the API response
        match = Match(home=home, away=away, stadium=stadium, match_id=id, time_stamp=timestamp)

        # If the timestamp is not in the schedule as a key, add it and set the value to a list containing the match
        if timestamp not in schedule:
            schedule[timestamp] = [match]
        # Otherwise, append the match to the appropriate value in the dictionary
        else:
            schedule[timestamp].append(match)

        # Check if home and away teams are part of the unique team dict, if not add them
        for team in [home, away]:
            if team not in unique_teams:
                unique_teams[team] = 0

        stadiums.add(f'{stadium}, {city}, {country}')

    # Create the dictionary of travel times by passing in the list of stadiums
    travel_times = _create_travel_times(list(stadiums), sim_mode=sim_mode)

    # Inserted data into the schedule dictionary may be out of order, sort it and add to a new dictionary
    sorted_schedule = sorted(schedule)
    new_schedule = {}
    for x in sorted_schedule:
        new_schedule[x] = schedule[x]
    schedule = list(new_schedule.values())

    # Create the season data object, passing in the updated schedule list, unique teams and travel times dictionaries
    season = SeasonData(schedule=schedule, team_dict=unique_teams, travel_dict=travel_times)

    return season


def _convert_schedule_data(schedule: {datetime: [Match]}) -> [[Match]]:
    """
    Given a dictionary with keys of type datetime and values as lists of Matches, convert into a list of Match sub-lists

    No longer needed as of 8/26/25, replaced with one line conversion instead

    Args:
        schedule: {datetime: [Match]}, keys are datetime entries and values are lists of Match objects

    Returns:
        [[Match]], each element in the list is a time slot and all games that happen during that time slot are in the
        sub-list
    """
    return [schedule[k] for k in schedule]


def _create_travel_times(stadiums: [str], sim_mode: bool = False) -> {frozenset[str]: int}:
    """
    Given a list of stadiums, create a dictionary to assist with finding the travel time between two stadiums

    Args:
        stadiums: [str], list of stadiums concatenated with their country to help with locating in the API request
        sim_mode: bool, control on making excessive API calls, copied data from previous call to python module

    Returns:
        {frozenset[str]: int}, keys are string frozenset, values are travel time in seconds between them
    """
    # Save on excessive API calls, previous loaded data is available to use instead
    if sim_mode:
        return travel_simulated_times
    else:
        # Set up the dictionary that will be returned
        travel_times: {frozenset[str]: int} = {}

        # There is a limit of 10 to the number of locations that can be included as origins/destinations, the provided
        # list of stadiums is going to have to be broken down into sizeable chunks of 10 max each
        parts = []
        while len(stadiums) > 0:
            # If stadiums is greater than or equal to 10, append a sub-list of 10 stadiums to parts and update stadiums
            if len(stadiums) >= 10:
                parts.append(stadiums[:10])
                stadiums = stadiums[10:]
            # Otherwise append the remainder of stadiums to parts and clear stadiums variable
            else:
                parts.append(stadiums)
                stadiums = []

        """
        You can think of finding the travel times between all the stadiums as a matrix of all the possible stadiums,
        stadiums A through D would look like the following:
        
            A   B   C   D
        A   0   1   2   3   
        B   1   0   4   5   
        C   2   4   0   6   
        D   3   5   6   0
        
        It mirrors itself along the diagonal where row index equals column index, so we could ignore half of those values and
        only focus on filling in one half of the travel time values for these because we can assume that travel time between
        stadium A to B is the same as B to A. 
        
        But in a case where there are 20+ stadiums in a season, that is 400 total combinations but only 190 unique ones and 
        a limit of 10 origins/destinations each, the way I do this is by splitting the stadium list into chunks of 10 and
        then use a frozenset to show the unique combinations between those chunks. Chunk A could be stadiums 1-10 and B 
        would be 11-20 and the frozenset would show the combinations: A, AB and B indicating AxA, AxB, and BxB.
        
        This is extendable to larger quantities of stadiums and would make the minimum API calls to cover all the combos.
        """
        search_combos: {frozenset[str]: str} = {}

        # Create all the combinations given the number of 10 sized chunks in the parts variable
        for column in range(len(parts)):
            for row in range(len(parts)):
                # The value in the dictionary wasn't important so foo is used
                search_combos[frozenset((column, row))] = 'foo'

        # Now that all the combinations are created, we iterate through them all and use them to make the API calls
        for combo in search_combos:
            foo = list(combo)
            # If foo is larger than 1, it means there are 2 values such as AB or BC
            if len(foo) > 1:
                # Get the origins/destinations list to be used later when creating the travel times dictionary
                origins_list = parts[foo[0]]
                destinations_list = parts[foo[1]]
            # Otherwise there is only one item in foo and  indicates the origins/destinations chunks are the same: AxA
            else:
                # Since there is only one chunk, origins and destinations are the same
                origins_list = destinations_list = parts[foo[0]]
            '''
            Amazingly, checking in on this 8/26/25 has revealed this has been antiquated as of 8/18/25
            # The https string that will be requested
            https_str = f'https://maps.googleapis.com/maps/api/distancematrix/json?'\
                        f'destinations={destinations}' \
                        f'&origins={origins}' \
                        f'&key={API_KEY}' \
                        f'&mode=TRANSIT'
    
            x = requests.get(https_str)
            x = x.json()
            '''

            # The new method requires sending an HTTP Post request with parameters as part of the request body
            request_url = "https://routes.googleapis.com/distanceMatrix/v2:computeRouteMatrix"
            headers = {
                "Content-Type": "application/json",
                "X-Goog-Api-Key": ROUTES_API_KEY,
                "X-Goog-FieldMask": "originIndex,destinationIndex,duration,distanceMeters"
            }
            request_body = _create_request_body(origins=origins_list, destinations=destinations_list)
            response = requests.post(request_url, headers=headers, json=request_body).json()

            for x in response:
                # Take the provided origin/destination and trim anything past first comma in name
                origin = trim_location(origins_list[x['originIndex']])
                destination = trim_location(destinations_list[x['destinationIndex']])

                duration = x['duration'][:-1]  # remove the 's' seconds unit

                # Create a frozenset key for travel times dictionary out of the origin/destination
                key = frozenset((origin, destination))
                if key not in travel_times:
                    travel_times[key] = duration
        return travel_times


def _create_waypoint(place: str) -> {str: {str: str}}:
    """
    Given a place string value, create the necessary waypoint dictionary for the request body

    Args:
        place: str, name of the location that will be included as the origin/destination in the request
    """
    return {
        "waypoint": {
            "address": place
        }
    }


def _create_locations_dict(locations: [str]):
    """
    Given a list of location strings, create the dictionary of waypoints necessary for the request body

    Args:
        locations: [str], string values of the locations that are either the origins/destinations
    """
    location_list = []
    for x in locations:
        location_list.append(_create_waypoint(x))
    return location_list


def _create_request_body(origins: [str], destinations: [str]):
    """
    Create the request body given a list of origins and destinations

    Args:
        origins: [str], list of origins
        destinations: [str], list of destinations
    """
    # TODO: extend this to accept different types of travel mode, DRIVE is the only one that was consistent in Japan
    return {
        "origins": _create_locations_dict(origins),
        "destinations": _create_locations_dict(destinations),
        "travelMode": "DRIVE"
    }


def trim_location(location: str) -> str:
    """
    Given a location name, remove everything after the first comma, typically formatted STADIUM, CITY, COUNTRY

    Args:
        location: [str], name of stadium location that was used in the request

    Returns:
        str: properly formatted string
    """
    first_comma = location.index(',')
    trimmed = location[:first_comma]
    return trimmed

# Don't need this anymore but learned about url encoding so leaving it here for now
# def _encode_url_params(locations: [str]) -> str:
#     """
#     As of 8/18/2025 this method of making request to get distance matrix has been antiquated
#
#     Encode a list of strings together to prepare for the Distance Matrix API call
#
#     Args:
#         locations: [str], list of strings that need to be encoded
#
#     Returns:
#         str, the final encoded string of all the provided strings
#     """
#     SPACE = '%20'  # %20 -> spaces in strings
#     PIPE = '%7C'  # %7C -> pipe character separator | between items in a parameter ex: origins=Point A | Point B
#     COMMA = '%2C'  # %2C -> comma in a string
#
#     location_str = ""
#     for stadium in locations:
#         # Replace the commas and spaces with the appropriate encoding
#         stadium = stadium.replace(',', COMMA)
#         stadium = stadium.replace(' ', SPACE)
#
#         if location_str:
#             # Insert the pipe encoder when necessary to separate multiple params
#             stadium = PIPE + stadium
#         # Concatenate the encoded string to the final string to be returned
#         location_str += stadium
#
#     return location_str
