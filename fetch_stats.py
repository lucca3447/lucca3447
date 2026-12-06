import json
import os
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).parent
STATS_FILE = ROOT / "stats.json"
USERNAME = os.environ.get("GITHUB_USERNAME", "lucca3447")
EXCLUDED_REPOS = {USERNAME.lower()}
EXCLUDED_LANGUAGES = {"Jupyter Notebook"}


def request_json(url: str, headers: dict) -> dict | list:
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_stats(username: str, token: str = "", existing: dict | None = None) -> dict:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "lucca3447-profile-builder",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    user = request_json(f"https://api.github.com/users/{urllib.parse.quote(username)}", headers)
    repos = request_json(
        f"https://api.github.com/users/{urllib.parse.quote(username)}/repos?per_page=100&type=owner",
        headers,
    )

    own_repos = [r for r in repos if not r.get("fork")]
    repo_count = len(own_repos) if own_repos else int(user.get("public_repos", 0))
    stars = sum(int(r.get("stargazers_count", 0)) for r in own_repos)

    lang_bytes: dict[str, int] = {}
    for repo in own_repos:
        if repo["name"].lower() in EXCLUDED_REPOS:
            continue
        langs = request_json(repo["languages_url"], headers)
        for name, size in langs.items():
            if name in EXCLUDED_LANGUAGES:
                continue
            lang_bytes[name] = lang_bytes.get(name, 0) + int(size)

    prev_metrics = existing.get("metrics", {}) if existing else {}
    commits = int(prev_metrics.get("commits", 0))
    try:
        commit_search = request_json(
            f"https://api.github.com/search/commits?q=author:{urllib.parse.quote(username)}&per_page=1",
            headers,
        )
        commits = int(commit_search.get("total_count", commits))
    except urllib.error.HTTPError:
        pass

    prs = int(prev_metrics.get("pull_requests", 0))
    try:
        pr_search = request_json(
            f"https://api.github.com/search/issues?q=author:{urllib.parse.quote(username)}+type:pr&per_page=1",
            headers,
        )
        prs = int(pr_search.get("total_count", prs))
    except urllib.error.HTTPError:
        pass

    total_bytes = sum(lang_bytes.values()) or 1
    top_langs = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)[:4]
    languages = [
        {
            "name": name,
            "bytes": size,
            "percent": round((size / total_bytes) * 100, 1),
        }
        for name, size in top_langs
    ]

    return {
        "username": username,
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "metrics": {
            "commits": commits,
            "stars": stars,
            "pull_requests": prs,
            "repositories": repo_count,
        },
        "languages": languages,
    }


def main() -> None:
    existing = json.loads(STATS_FILE.read_text(encoding="utf-8")) if STATS_FILE.exists() else None
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    stats = fetch_stats(USERNAME, token=token, existing=existing)
    STATS_FILE.write_text(json.dumps(stats, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Updated {STATS_FILE.relative_to(ROOT)}: {stats['metrics']}")


if __name__ == "__main__":
    main()
