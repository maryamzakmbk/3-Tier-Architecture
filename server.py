"""Tier 2: processing server."""

from socket import *
import json
import re

HOST = "0.0.0.0"
PORT = 5000

DB_HOST = "localhost"
DB_PORT = 6000

DAMPING_FACTOR = 0.8
RANK_ITERATIONS = 10


def receive_all(connection):
    parts = []
    while True:
        part = connection.recv(4096)
        if not part:
            break
        parts.append(part)
    return b"".join(parts)


def get_all_links(page):
    return re.findall(r'<a\s+[^>]*href=["\']([^"\']+)["\']', page, re.I)


def visible_words(page):
    text = re.sub(r"<[^>]+>", " ", page)
    return re.findall(r"[A-Za-z0-9']+", text.lower())


def crawl_web(seed, cache):
    to_crawl = [seed]
    crawled = set()
    index = {}
    graph = {}

    while to_crawl:
        page = to_crawl.pop()
        if page in crawled or page not in cache:
            continue

        content = cache[page]
        links = [url for url in get_all_links(content) if url in cache]
        graph[page] = links

        for word in set(visible_words(content)):
            index.setdefault(word, []).append(page)

        to_crawl.extend(url for url in links if url not in crawled)
        crawled.add(page)

    return index, graph


def compute_ranks(graph):
    page_count = len(graph)
    ranks = {page: 1.0 / page_count for page in graph}

    for _ in range(RANK_ITERATIONS):
        new_ranks = {}
        for page in graph:
            incoming_rank = sum(
                DAMPING_FACTOR * ranks[source] / len(outlinks)
                for source, outlinks in graph.items()
                if outlinks and page in outlinks
            )
            new_ranks[page] = (
                (1.0 - DAMPING_FACTOR) / page_count + incoming_rank
            )
        ranks = new_ranks

    return ranks


def search(index, ranks, keyword):
    pages = list(dict.fromkeys(index.get(keyword.lower(), [])))
    pages.sort(key=lambda page: ranks.get(page, 0.0), reverse=True)
    return [
        {"url": page, "rank": round(ranks.get(page, 0.0), 6)}
        for page in pages
    ]


def request_database():
    db_socket = socket(AF_INET, SOCK_STREAM)
    db_socket.connect((DB_HOST, DB_PORT))
    db_socket.sendall(json.dumps({"action": "get_cache"}).encode("utf-8"))
    response = json.loads(receive_all(db_socket).decode("utf-8"))
    db_socket.close()

    if not response.get("success"):
        raise RuntimeError(response.get("error", "Database request failed"))

    return response["seed"], response["cache"]


seed, cache = request_database()
index, graph = crawl_web(seed, cache)
ranks = compute_ranks(graph)
del cache

print("PROCESSING SERVER is running.", flush=True)
print(f"Index calculated: {len(index)} keywords", flush=True)
print(f"Ranks calculated: {len(ranks)} pages", flush=True)

s = socket(AF_INET, SOCK_STREAM)
s.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
s.bind((HOST, PORT))
s.listen(5)
print(f"Listening for clients on {HOST}:{PORT}", flush=True)

try:
    while True:
        conn, addr = s.accept()
        try:
            keyword = conn.recv(1024).decode("utf-8").strip()

            if not keyword:
                response = {
                    "success": False,
                    "error": "The keyword cannot be empty.",
                    "results": []
                }
            else:
                results = search(index, ranks, keyword)
                response = {
                    "success": True,
                    "keyword": keyword,
                    "results": results
                }

            conn.sendall(json.dumps(response).encode("utf-8"))
            print(
                f"Client {addr[0]} searched {keyword!r}: "
                f"{len(response['results'])} result(s)",
                flush=True
            )
        except Exception as error:
            print("Server error:", error, flush=True)
        finally:
            conn.close()
finally:
    s.close()
