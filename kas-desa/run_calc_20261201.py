import json, subprocess, sys
from datetime import datetime, timezone, timedelta

KAS_PATH = "/home/hatch/workspace/pinarak/kas-desa/kas.json"
ACCOUNT = "17841467282682017"
CLI = "/opt/hatch/bin/instagram-cli"

with open(KAS_PATH) as f:
    kas = json.load(f)

posts_by_id = {}
cursor = None
pages = 0
seen_cursors = set()
while True:
    cmd = [CLI, "posts", "--account-id", ACCOUNT, "--limit", "50", "--post-types", "POST,REEL"]
    if cursor:
        cmd += ["--after", cursor]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"FAIL page {pages+1} exit={r.returncode} stderr={r.stderr[:500]} stdout={r.stdout[:500]}")
        sys.exit(1)
    try:
        data = json.loads(r.stdout)
    except Exception as e:
        print(f"JSON parse fail page {pages+1}: {e}")
        sys.exit(1)
    if data.get("provider_error"):
        print(f"provider_error page {pages+1}: {data['provider_error']}")
        sys.exit(2)
    pages += 1
    new = 0
    for p in data.get("posts", []):
        pid = p.get("post_id")
        if pid and pid not in posts_by_id:
            posts_by_id[pid] = p
            new += 1
    print(f"page {pages}: count={data.get('count')} new_unique={new} has_next={data.get('has_next_page')}")
    if not data.get("has_next_page"):
        break
    nxt = data.get("next_cursor")
    if not nxt or nxt in seen_cursors or new == 0:
        print(f"stop pagination: cursor reuse or no new items, next={nxt}")
        break
    seen_cursors.add(nxt)
    cursor = nxt
    if pages >= 10:
        print("stop: page limit 10")
        break

print(f"total unique posts fetched: {len(posts_by_id)}")

tarif_like = kas["tarif"]["like"]
saldo = kas["saldo"]
now = datetime.now(timezone(timedelta(hours=7))).isoformat()
today = now[:10]

details = []  # (url, like_diff, comment_diff)
total_like_baru = 0
new_posts = []

for pid, p in posts_by_id.items():
    cur_like = p.get("likes") or 0
    cur_comment = p.get("comments") or 0
    url = p.get("url") or ""
    if pid not in kas["postingan"]:
        kas["postingan"][pid] = {
            "komentar_terhitung": cur_comment,
            "like_terhitung": cur_like,
            "share_terhitung": 0,
            "url": url,
        }
        new_posts.append((pid, url, cur_like, cur_comment))
        continue
    entry = kas["postingan"][pid]
    like_diff = cur_like - entry.get("like_terhitung", 0)
    comment_diff = cur_comment - entry.get("komentar_terhitung", 0)
    if like_diff > 0 or comment_diff > 0:
        details.append((url, max(like_diff,0), max(comment_diff,0), cur_like, cur_comment))
    if like_diff > 0:
        total_like_baru += like_diff
        entry["like_terhitung"] = cur_like
    if comment_diff > 0:
        entry["komentar_terhitung"] = cur_comment
    if url and not entry.get("url"):
        entry["url"] = url
    # share_terhitung never touched

kas_masuk = total_like_baru * tarif_like
if kas_masuk > 0:
    saldo += kas_masuk
    kas["saldo"] = saldo
    parts = "; ".join(f"{url} +{ld} like" for url, ld, cd, cl, cc in details if ld>0)
    kas["riwayat"].append({
        "kas_masuk": kas_masuk,
        "keterangan": f"kalkulasi harian {today} ({parts})",
        "like_baru": total_like_baru,
        "saldo_sesudah": saldo,
        "share_baru": 0,
        "waktu": now,
    })
kas["terakhir_dihitung"] = now

with open(KAS_PATH, "w") as f:
    json.dump(kas, f, indent=2, ensure_ascii=False, sort_keys=True)
    f.write("\n")

print(f"DETAILS: {json.dumps(details)}")
print(f"NEW_POSTS_BASELINE: {json.dumps(new_posts)}")
print(f"TOTAL_LIKE_BARU={total_like_baru} KAS_MASUK={kas_masuk} SALDO={saldo}")
# also list kas posts not seen in fetch
missing = [pid for pid in kas['postingan'] if pid not in posts_by_id]
print(f"KAS_POSTS_NOT_IN_FETCH: {json.dumps(missing)}")
