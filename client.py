"""Tier 1: user interface."""

from socket import *
import json

SERVER_HOST = "localhost"
SERVER_PORT = 5000

s = socket(AF_INET, SOCK_STREAM)
s.connect((SERVER_HOST, SERVER_PORT))

keyword = input("Enter a keyword: ")
s.sendall((keyword + "\n").encode("utf-8"))

parts = []
while True:
    part = s.recv(4096)
    if not part:
        break
    parts.append(part)
s.close()

response = json.loads(b"".join(parts).decode("utf-8"))

print("\nSearch Results:")
if not response.get("success"):
    print(response.get("error", "Search failed."))
elif not response["results"]:
    print("No results found.")
else:
    for result in response["results"]:
        print(f"{result['url']}  [rank={result['rank']:.6f}]")
