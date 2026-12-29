"""Tier 3: database server."""

from socket import *
import json

HOST = "0.0.0.0"
PORT = 6000

SEED = "http://udacity.com/cs101x/urank/index.html"

CACHE = {
    SEED: """<html><body><h1>Dave's Cooking Algorithms</h1>
    <p>Here are my favorite recipes:</p><ul>
    <li><a href="http://udacity.com/cs101x/urank/hummus.html">Hummus Recipe</a></li>
    <li><a href="http://udacity.com/cs101x/urank/arsenic.html">World's Best Hummus</a></li>
    <li><a href="http://udacity.com/cs101x/urank/kathleen.html">Kathleen's Hummus Recipe</a></li>
    </ul><a href="http://udacity.com/cs101x/urank/nickel.html">Nickel Chef</a>
    <a href="http://udacity.com/cs101x/urank/zinc.html">Zinc Chef</a></body></html>""",
    "http://udacity.com/cs101x/urank/zinc.html": """<html><body><h1>The Zinc Chef</h1>
    <a href="http://udacity.com/cs101x/urank/nickel.html">the Nickel Chef</a>
    <p>For great hummus, try <a href="http://udacity.com/cs101x/urank/arsenic.html">this recipe</a>.</p>
    </body></html>""",
    "http://udacity.com/cs101x/urank/nickel.html": """<html><body><h1>The Nickel Chef</h1>
    <a href="http://udacity.com/cs101x/urank/kathleen.html">best Hummus recipe!</a>
    </body></html>""",
    "http://udacity.com/cs101x/urank/kathleen.html": """<html><body><h1>Kathleen's Hummus Recipe</h1>
    <ol><li>Open a can of garbanzo beans.</li><li>Crush them in a blender.</li>
    <li>Add tahini and lemon.</li></ol></body></html>""",
    "http://udacity.com/cs101x/urank/arsenic.html": """<html><body>
    <h1>The Arsenic Chef's World Famous Hummus Recipe</h1>
    <a href="http://udacity.com/cs101x/urank/nickel.html">Nickel Chef</a></body></html>""",
    "http://udacity.com/cs101x/urank/hummus.html": """<html><body><h1>Hummus Recipe</h1>
    <p>Go to the store and buy a container of hummus. Open it.</p></body></html>""",
}

s = socket(AF_INET, SOCK_STREAM)
s.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
s.bind((HOST, PORT))
s.listen(5)

print("DATABASE SERVER is running.", flush=True)
print(f"Private cache: {len(CACHE)} pages", flush=True)
print(f"Listening on {HOST}:{PORT}", flush=True)

try:
    while True:
        conn, addr = s.accept()
        try:
            request = json.loads(conn.recv(1024).decode("utf-8"))

            if request.get("action") == "get_cache":
                response = {"success": True, "seed": SEED, "cache": CACHE}
                print(f"Sent cache to server at {addr[0]}", flush=True)
            else:
                response = {"success": False, "error": "Unknown action"}

            conn.sendall(json.dumps(response).encode("utf-8"))
        except Exception as error:
            print("Database error:", error, flush=True)
        finally:
            conn.close()
finally:
    s.close()
