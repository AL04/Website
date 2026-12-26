"""Add new Medium and Substack posts to the Writing page.

Reads each feed below and rewrites the list between the POSTS markers in
writing/index.html. Feeds hold only the latest posts, so everything found so
far is kept in posts.json. Uses only Python's standard library.
"""
import datetime
import html
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

FEEDS = {
    "Medium": "https://medium.com/feed/@alessandrolevi",
    "Substack": "https://alessandrolevi.substack.com/feed",
}

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "writing" / "index.html"
DATA = ROOT / "posts.json"
START, END = "<!-- POSTS -->", "<!-- /POSTS -->"
CONTENT = "{http://purl.org/rss/1.0/modules/content/}encoded"


def fetch(address):
    request = urllib.request.Request(address, headers={"User-Agent": "Mozilla/5.0 (compatible; feed reader)"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read(20_000_000)


def picture_address(item):
    enclosure = item.find("enclosure")
    if enclosure is not None and enclosure.get("type", "").startswith("image"):
        address = enclosure.get("url", "")
    else:
        body = item.findtext(CONTENT) or item.findtext("description") or ""
        match = re.search(r'<img[^>]+src="([^"]+)"', body)
        address = html.unescape(match.group(1)) if match else ""
    return address if address.startswith("https://") else None


def read_feed(source, data, posts):
    for item in ET.fromstring(data).iter("item"):
        link = urlunsplit(urlsplit(item.findtext("link", "").strip())._replace(query="", fragment=""))
        if link.startswith("https://"):
            posts[link] = {
                "title": item.findtext("title", "").strip(),
                "source": source,
                "date": parsedate_to_datetime(item.findtext("pubDate")).date().isoformat(),
                "picture": picture_address(item),
            }


def render(posts):
    rows = []
    for link, post in sorted(posts.items(), key=lambda entry: entry[1]["date"], reverse=True):
        month = datetime.date.fromisoformat(post["date"]).strftime("%B %Y")
        picture = ""
        if post["picture"]:
            picture = (
                f'<img src="{html.escape(post["picture"])}" alt="" loading="lazy"'
                ' referrerpolicy="no-referrer" onerror="this.remove()">'
            )
        rows.append(
            f'<li><a href="{html.escape(link)}">'
            f'<span class="thumb {post["source"].lower()}">{picture}</span>'
            f'<b>{html.escape(post["title"])}</b></a>'
            f'<small>{post["source"]} · <time datetime="{post["date"]}">{month}</time></small></li>'
        )
    return '<ul class="posts">\n' + "\n".join(rows) + "\n</ul>"


def main():
    saved = json.loads(DATA.read_text("utf-8")) if DATA.exists() else {"posts": {}}
    posts, failed = saved["posts"], False
    for source, address in FEEDS.items():
        if not address:
            continue
        try:
            read_feed(source, fetch(address), posts)
        except Exception as error:
            print(f"Could not read {source}: {error}", file=sys.stderr)
            failed = True
    # The month changes the file at least once a month. GitHub turns off scheduled
    # jobs in public repositories after 60 days without a change.
    saved["checked"] = datetime.date.today().strftime("%Y-%m")
    DATA.write_text(json.dumps(saved, indent=1, ensure_ascii=False) + "\n", "utf-8")
    page = PAGE.read_text("utf-8")
    before, rest = page.split(START)
    after = rest.split(END)[1]
    PAGE.write_text(f"{before}{START}\n{render(posts)}\n{END}{after}", "utf-8")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
