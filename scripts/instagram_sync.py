"""Vai buscar as últimas publicações do Instagram e guarda-as no site.

Corre na GitHub Action .github/workflows/instagram.yml.
Precisa do segredo IG_TOKEN (token de longa duração da Instagram API).
As imagens são descarregadas para a pasta ig/, porque os links do Instagram expiram.
"""
import json
import os
import pathlib
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone

LIMIT = 12
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT_JSON = ROOT / "instagram.json"
IMG_DIR = ROOT / "ig"
API = "https://graph.instagram.com"


def get_json(url):
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.load(r)


def main():
    token = os.environ.get("IG_TOKEN", "").strip()
    if not token:
        print("IG_TOKEN não definido: nada a fazer.")
        return 0

    # Renova o token (prolonga a validade de 60 dias). Falhar aqui não é grave.
    try:
        get_json(f"{API}/refresh_access_token?" + urllib.parse.urlencode(
            {"grant_type": "ig_refresh_token", "access_token": token}))
    except Exception as e:  # noqa: BLE001
        print("Aviso: não foi possível renovar o token:", e)

    fields = "id,caption,media_type,media_url,thumbnail_url,permalink,timestamp"
    data = get_json(f"{API}/me/media?" + urllib.parse.urlencode(
        {"fields": fields, "limit": LIMIT, "access_token": token}))

    IMG_DIR.mkdir(exist_ok=True)
    posts, keep = [], set()
    for item in data.get("data", [])[:LIMIT]:
        src = item.get("thumbnail_url") if item.get("media_type") == "VIDEO" else item.get("media_url")
        if not src:
            continue
        name = f"{item['id']}.jpg"
        path = IMG_DIR / name
        if not path.exists():
            urllib.request.urlretrieve(src, path)
        keep.add(name)
        posts.append({
            "id": item["id"],
            "type": item.get("media_type"),
            "caption": item.get("caption", ""),
            "permalink": item.get("permalink"),
            "timestamp": item.get("timestamp"),
            "image": f"ig/{name}",
        })

    # Apaga imagens de publicações que já saíram da lista
    for f in IMG_DIR.glob("*.jpg"):
        if f.name not in keep:
            f.unlink()

    old = json.loads(OUT_JSON.read_text(encoding="utf-8")) if OUT_JSON.exists() else {}
    if old.get("posts") == posts:
        print("Sem publicações novas.")
        return 0

    OUT_JSON.write_text(json.dumps({
        "updated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "posts": posts,
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(posts)} publicações guardadas.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
