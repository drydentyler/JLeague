from plan import Plan
from helpers import create_season_data
from datetime import timedelta

# Create the season data object of the 2025 season for a given league id
season_data = create_season_data(league_id=98, sim_mode=True)

schedule = season_data.schedule
schedule_len = len(season_data.schedule)

# Create an empty plan that will be manipulated to contain Matches, pass in unique teams
plan = Plan(season_data.unique_teams, season_data.travel_times)
fastest_plan: {int: []} = {}

# Global variable that is the standard for the total number of seconds for the minimum plan
record_seconds = 0


def find_combinations(schedule_data, index=0):
    """
    Recursive function that walks through the schedule and adds viable matches to the plan

    Args:
        schedule_data: [[Match]], the schedule of all fixtures/matches for the league
        index: int, default value 0, the index of the schedule to check for viable matches to add to the plan
    """
    # The global variable record_seconds is the standard that will be checked to see if a plan can be done in less time
    global record_seconds, plan, fastest_plan

    try:
        # Iterate through the current sublist and recurse for the next list
        for match in schedule_data[index]:
            # Validate each game is viable (reachable in amount of time and adds unique teams), truthy or falsey value
            seconds = plan.validate_next_match(match)
            if bool(seconds):
                # Given the game is viable, if there is already a plan created, check if adding this game would be
                # greater than the current plan duration

                # This would indicate while the game is viable, anything past this point doesn't make sense in terms
                # of time

                # Record seconds is only set when a complete plan has been created, hence why it will be larger than 0
                # and that is the standard to be comparing future plans to, it will remain 0 until a plan is done
                if 0 < record_seconds < plan.duration + seconds:
                    return
                else:
                    # Otherwise add the match to the plan, and recursively call find_combinations on the next index val
                    match.duration_delta = seconds
                    plan.add_match(match)

                    # If the plan has unique teams count equal to the number of teams in the league, all the teams have
                    # been seen and the plan should be evaluated
                    if plan.unique_count == plan.teams_to_see:
                        # record_seconds is 0 if this is the first successful plan, otherwise check if the current plan
                        # duration is less than the current record_seconds
                        if record_seconds == 0 or plan.duration <= record_seconds:
                            # Update the record_seconds variable to equal the plan duration
                            record_seconds = plan.duration

                            # Check if the duration has been added to the viable plans dictionary
                            if plan.duration not in fastest_plan:
                                # If it isn't already a key, add it with a list of the matches as an element in a list
                                fastest_plan[plan.duration] = [[m for m in plan.plan]]
                            else:
                                # If key is already in the dict, append another list element which is a list of matches
                                fastest_plan[plan.duration].append([m for m in plan.plan])

                            # A successful plan has been created, remove the last added match to continue searching
                            plan.remove_last_match()
                        return
                    else:
                        # If the next index is out of bounds, return
                        if index + 1 > len(schedule_data):
                            return
                        # Otherwise continue recursively calling the function at the next index
                        find_combinations(schedule_data, index + 1)
                    # Remove the last match from the plan after all combos have been checked from this point
                    plan.remove_last_match()
            # If match is the last in its time slot and not viable, recursively call find_combinations on next index
            elif schedule_data[index][-1] == match:
                # Check again if the next index is out of bounds, if so return otherwise continue searching
                if index + 1 > len(schedule_data):
                    return
                find_combinations(schedule_data, index + 1)
    except Exception as e:
        print(f"{e}: {plan.plan[-1].id}")


# For every time slot in the schedule up to the last 9, call find_combinations on each index as a starting point
for i in range(0, len(schedule)-9):
    print('Searching for plans: ', round((i/(len(schedule)-9))*100, 2), '%')
    find_combinations(schedule, i)
print('Done.')


# Just a way of printing it pretty to the console
if fastest_plan:
    for k in fastest_plan.keys():
        td = timedelta(seconds=k)
        if len(fastest_plan[k]) > 1:
            print(f'Duration: {td.days} days {td.seconds // 3600} hours {(td.seconds // 60) % 60} seconds')
            for p in fastest_plan[k]:
                for m in p:
                    print(m)
                print(f'Games: {len(p)}')
                print('-'*100)
        else:
            print(f'Duration: {td.days} days {td.seconds // 3600} hours {(td.seconds // 60) % 60} seconds')
            for m in fastest_plan[k][0]:
                print(m)
            print(f'Games: {len(fastest_plan[k][0])}')
        print('#'*100)
else:
    print('No successful plans were made.')
