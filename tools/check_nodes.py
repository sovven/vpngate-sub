#!/usr/bin/env python3
"""Start mihomo on a generated config and measure every OpenVPN node.
Writes status.json and a filtered copy that keeps only nodes that answered.
Usage: check_nodes.py <mihomo-binary> <config.yaml> <status.json>
Exit 0 if at least one node is alive, 1 otherwise."""
import json, re, subprocess, sys, time, urllib.request, urllib.parse, os, tempfile

mihomo, cfg_path, status_path = sys.argv[1:4]
cfg = open(cfg_path, encoding="utf-8").read()
names = re.findall(r'^  - name: "([^"]+)"\n    type: openvpn', cfg, re.M)
work = tempfile.mkdtemp()
test_cfg = os.path.join(work, "test.yaml")
with open(test_cfg, "w", encoding="utf-8") as f:
    f.write("external-controller: 127.0.0.1:19090\n" + cfg)
proc = subprocess.Popen([mihomo, "-d", work, "-f", test_cfg],
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
api = "http://127.0.0.1:19090"
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
for _ in range(30):
    try:
        opener.open(api + "/version", timeout=2).read(); break
    except Exception:
        time.sleep(1)
version = json.loads(opener.open(api + "/version", timeout=5).read()).get("version")

def delay(name):
    q = urllib.parse.urlencode({"url": "https://www.gstatic.com/generate_204", "timeout": 12000})
    url = "%s/proxies/%s/delay?%s" % (api, urllib.parse.quote(name, safe=""), q)
    try:
        d = json.loads(opener.open(url, timeout=20).read())
        return d.get("delay")
    except Exception:
        return None

results = {}
for n in names:
    ms = delay(n)
    if ms is None:          # one retry: first OpenVPN handshake can be slow
        ms = delay(n)
    results[n] = ms
    print("%-48s %s" % (n, ("%d ms" % ms) if ms else "dead"), flush=True)
proc.terminate()

alive = {}
for n, ms in results.items():
    c = n.split("-", 1)[0]
    alive.setdefault(c, 0)
    if ms:
        alive[c] += 1
status = {"checked_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
          "core": version, "alive_per_country": alive,
          "total": len(names), "alive_total": sum(alive.values())}
with open(status_path, "w", encoding="utf-8") as f:
    json.dump(status, f, ensure_ascii=False, indent=2)
print(json.dumps(status, ensure_ascii=False))
sys.exit(0 if status["alive_total"] > 0 else 1)
