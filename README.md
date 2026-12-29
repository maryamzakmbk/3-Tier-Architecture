# THREE-TIER WEB SEARCH APPLICATION

This project is a small Python application that demonstrates a three-tier client/server design. The client sends a keyword to the processing server. The processing server retrieves a collection of HTML pages from the database server, creates a keyword index, calculates page ranks, and returns matching URLs.

## ARCHITECTURE

Tier 1 — Client (client.py)
Prompts the user for a keyword and displays matching URLs and their ranks.

Tier 2 — Processing Server (server.py)
Gets the page cache, indexes words, calculates page ranks, and handles search requests.

Tier 3 — Database Server (db.py)
Stores and serves the sample HTML pages to the processing server.

The sample pages are stored in memory in db.py. No separate database installation or third-party packages are required.

## REQUIREMENTS

- Python 3
- No third-party packages

HOW TO RUN THE APPLICATION

Open three terminal windows in the project directory. Start the programs in the following order and leave the first two running.

Terminal 1 — Start the database server:

    python db.py

Terminal 2 — Start the processing server:

    python server.py

Wait until the server says it is listening for clients on port 5000.

Terminal 3 — Start the client:

    python client.py

Enter a keyword such as hummus, recipe, or chef. The search is case-insensitive. If no indexed page contains the keyword, the client reports that no results were found.

On Windows, use "py" instead of "python" if that is the command configured for Python. For example:

    py db.py

## CONFIGURATION

The default hosts and ports are set near the top of each Python file:

Database server: 0.0.0.0, port 6000
Processing server: 0.0.0.0, port 5000
Processing server database address: localhost, port 6000
Client processing server address: localhost, port 5000

The default settings work when all three programs run on one computer. If they run on different computers, update the host settings to use reachable addresses and allow the required TCP ports through the firewall.

## NOTES

- Start the database server before the processing server.
- The processing server gets the page cache and builds its index once when it starts.
- Restart the processing server after changing the page cache in db.py.
- The sample cache is stored in memory and resets when db.py restarts.
- The rank calculation uses a fixed number of iterations and a damping factor configured in server.py.

## PROJECT FILES

client.py — Tier 1: command-line search client
server.py — Tier 2: indexing, ranking, and search service
db.py — Tier 3: sample page cache service
README.md — Project documentation
