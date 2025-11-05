# J-League Project ReadMe
## Description
This project was born from an idea I had in December 2024 to try and see all
the top-flight Japanese soccer teams play in the shortest amount of time
possible while I am living in Japan, not necessarily visit every Japanese 
soccer stadium. The result was initially a single Python file that would 
print out the first feasible plan to see every team and then print out each
subsequently faster option while searching through the rest of the season
schedule.

## How to use it
As of right now (11/4/2025) everything is hardco
ded so there is no user input for the 
league or season so this will only check the J-League and 2025. There also isn't a
setup/install file yet but the _requests_ package must be installed for it to work.

First, create a Python file named _api_keys.py_ and add your API keys for the Rapid API's
[API-FOOTBALL](https://rapidapi.com/api-sports/api/api-football) and Google's [Routes API](https://developers.google.com/maps/documentation/routes)
with the variable names _SOCCER_API_KEY_ and _ROUTES_API_KEY_ respectively.
Finally, simply run the _main.py_ file and the output will be printed in the console.

## How it works
This project utilizes two APIs to get all the information needed to find the fastest
way to see every team, one is Rapid API's API-FOOTBALL and the other is the Google
Routes Distance Matrix API. Given the currently hardcoded input for the sports league
and the season year, a simple request is made to API-FOOTBALL for the full season 
schedule.

That season schedule is then parsed through to gather several key pieces of information
such as all the teams that need to be seen, every team's stadium and the schedule itself
which is organized into a list of Match objects grouped by the date and time the match
takes place, so all matches happening on 11/4/2025 at 1300 are separated from those
held on the same day but at 1700.
- A Match is a simple class that contains information such as the match id, home and away team names, stadium name, timestamp and something I called a 
- A match is considered _'reachable'_ or _'viable'_ if one could sit and watch one match completely and travel to the next before it begins, the difference in seconds from when the later match begins and the one before it began is the duration delta

Before returning the full season data to begin searching for the fastest path, the 
list of stadiums from the season schedule is used to create a distance matrix to 
facilitate determining if matches are _'reachable'_. There are more comprehensive notes
and comments available in the _helpers.py_ file where this takes place, but this
distance matrix will be returned as part of the season data object that will be parsed
for the fastest route.

Finally, the program will begin looking at each timeslot of the schedule and each 
match that takes place during that timeslot. If the game is considered reachable from
the most recent match then it will be added to the fastest path variable, and it's 
duration delta attribute will be updated. If the fastest path variable reaches the 
number of teams in that league, it will print out that fastest path and continue searching.
Only if it finds one that is faster than that will it print anything else out to the 
console.

## Important Notes and things I learned while working on this project

### Working with App Execution Aliases and venv
I had issues with bringing this project to a new computer which was that
this one didn't have the _requests_ package installed. 

I then tried to install it in the virtual environment but was having issues because this
project was just copied straight from my old computer it was looking for
Python at the old file location. Once that was updated and the old venv
was removed, I tried recreating a venv, but it was having an issue with
using Python again. This was because it was trying to use the Python version
from the Windows Store and I needed to disable the App execution aliases in
the settings. In `Settings > Apps > Advanced app settings`, locate _python_ and
_python3_ and click disable, confirm the change was saved by running `python
--version`. 

But that change was not persisting either, the solution was to 
manually remove those python versions in the file system. Locate _python.exe_
and _python3.exe_ in `C:\Users\{username}\AppData\Local\Microsoft\WindowsApps`
and concatenate '__store_stub'_ to their name to be reformatted as 
_'python_store_stub.exe'._

### Recursion and debugging
I had just taken a data structures and algorithms course before diving into
this project and started practicing dynamic programming and thought that 
those skills would carry easily into a simple single recursive function, but I was
wrong and it did end up taking a lot of careful debugging to figure out the
issues and intricacies of the problem I was trying to solve. Part of the issue
was running the program with the full season schedule each time but not
realizing issues would spring up half-way through and near the end of the season.
I had to slow my progress and create custom sample data to use and ensure I 
knew exactly what outcomes to expect to verify the program was running correctly.

### URL Encoding
The original method for creating the distance matrix involved a GET request to
the Google Distance Matrix API by encoding the destination and origin stadiums
into the https string. This required replacing all spaces, commas and pipe characters
with their appropriate ASCII encoding value.

```
SPACE = '%20'

PIPE = '%7C'  # between items in a parameter ex: origins=Point A | Point B
 
COMMA = '%2C'
```

The original function for replacing these characters with their ASCII encoding
is left in the _helpers.py_ file but commented out.

## Next Steps
Ultimately, I want to turn this into a fairly simple web app that can
receive a sports league and year and create a visual of what the fastest
plan would be to see every team play in a given league.

There is a lot of hardcoded elements that would have to change for this vision
to become a reality including expanding the league/sport selection to go beyond
just soccer, permitting different years/seasons, and alternative modes of
transportation, since the current version is set to driving only. Additionally,
a way for a user to add their own API keys for the sports API and Google Routes API.

Although, I believe the way I have written the creation of the distance matrix
should be extendable to leagues with more teams but this hasn't been tested
and confirmed yet.

There will also have to be a setup/install file created that will be ran upon
cloning this repo so that at minimum the _requests_ package is downloaded to the 
venv.