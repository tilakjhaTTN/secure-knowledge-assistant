import json
import httpx

API = "http://localhost:8000/ask"
CASES = json.load(open("eval/test_cases.json", encoding="utf-8"))

ok_ans = ok_ref = 0
n_ans = n_ref = 0
failures = []

for c in CASES:
    try:
        r = httpx.post(API, headers={"X-API-Key": c["key"]},
                       json={"question": c["question"]}, timeout=180)
        body = r.json()
    except Exception as e:
        failures.append((c["id"], "exception", str(e)))
        if c["type"] == "refusal":
            n_ref += 1
        else:
            n_ans += 1
        continue

    ans = (body.get("answer") or "").strip()
    cites = " ".join(body.get("citations") or [])

    if c["type"] == "refusal":
        n_ref += 1
        if ans.lower() == c["expect_answer_exact"].lower():
            ok_ref += 1
        else:
            failures.append((c["id"], "refusal", ans))
    else:
        n_ans += 1
        ans_ok = all(s.lower() in ans.lower() for s in c["expect_answer_contains"])
        cite_ok = all(s.lower() in cites.lower() for s in c["expect_citation_contains"])
        if ans_ok and cite_ok:
            ok_ans += 1
        else:
            failures.append((c["id"], "answerable", ans, cites))

print("=" * 60)
print(f"Answerable (Q1-35): {ok_ans}/{n_ans}")
print(f"Refusals  (Q36-44): {ok_ref}/{n_ref}")
print("=" * 60)
if failures:
    print("\nFAILURES:")
    for f in failures:
        print(" ", f)
else:
    print("\nAll tests passed.")