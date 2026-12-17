#!/usr/bin/env python3
"""GENESIS-INF VERIFIER — standalone checker for CAIN-42 evidence packages.

Python standard library only. Imports ZERO CAIN modules. Task code is read with `ast`
and executed only as isolated function bodies (no module imports run).

Two separate verdicts are printed and must never be merged:
  INTEGRITY  — files, hashes, Merkle roots, timestamps, seeds, lineage are intact and consistent.
  SCIENCE    — published numbers recompute from raw rows; contamination checks pass.
Integrity says the artifacts were not changed. It does not say any claim is true.

Usage:  python3 -I genesis_verify.py MANIFEST.json [--json OUT] [--root DIR]
Exit code 0 only if every check passes (SKIP counts as pass but is listed).
"""
import argparse, ast, hashlib, json, math, os, random, re, shutil, subprocess, sys

RESULTS = []  # (section, check_id, status, detail)

def rec(section, cid, ok, detail=""):
    st = ok if isinstance(ok, str) else ("PASS" if ok else "FAIL")
    RESULTS.append((section, cid, st, detail))

def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def get_path(obj, dotted):
    for k in dotted.split("."):
        obj = obj[int(k)] if isinstance(obj, list) else obj[k]
    return obj

def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()

# ---------------------------------------------------------------- statistics (stdlib)
def _betacf(a, b, x):
    qab, qap, qam = a + b, a + 1, a - 1
    c, d = 1.0, 1 - qab * x / qap
    d = 1 / (d if abs(d) > 1e-300 else 1e-300); h = d
    for m in range(1, 300):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1 + aa * d; d = 1 / (d if abs(d) > 1e-300 else 1e-300)
        c = 1 + aa / c if abs(1 + aa / c) > 1e-300 else 1e-300
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1 + aa * d; d = 1 / (d if abs(d) > 1e-300 else 1e-300)
        c = 1 + aa / c if abs(1 + aa / c) > 1e-300 else 1e-300
        de = d * c; h *= de
        if abs(de - 1) < 1e-14: break
    return h

def betainc(a, b, x):
    if x <= 0: return 0.0
    if x >= 1: return 1.0
    lb = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x)
    if x < (a + 1) / (a + b + 2):
        return math.exp(lb) * _betacf(a, b, x) / a
    return 1 - math.exp(lb) * _betacf(b, a, 1 - x) / b

def t_cdf(t, df):
    x = df / (df + t * t)
    p = 0.5 * betainc(df / 2, 0.5, x)
    return 1 - p if t > 0 else p

def t_ppf(q, df):
    lo, hi = -100.0, 100.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if t_cdf(mid, df) < q: lo = mid
        else: hi = mid
    return (lo + hi) / 2

def paired(diffs, conf=0.95):
    n = len(diffs); m = sum(diffs) / n
    if n < 2: return m, (m, m), 1.0
    sd = math.sqrt(sum((d - m) ** 2 for d in diffs) / (n - 1))
    se = sd / math.sqrt(n)
    tq = t_ppf(1 - (1 - conf) / 2, n - 1)
    if se == 0: return m, (m, m), (0.0 if m != 0 else 1.0)
    p = 2 * (1 - t_cdf(abs(m / se), n - 1))
    return m, (m - tq * se, m + tq * se), p

def holm(pvals):
    order = sorted(range(len(pvals)), key=lambda i: pvals[i]); adj = [0] * len(pvals); run = 0
    for r, i in enumerate(order):
        run = max(run, min(1, (len(pvals) - r) * pvals[i])); adj[i] = run
    return adj

# ---------------------------------------------------------------- RFC 3161 (DER, no crypto)
def _der_iter(buf, i=0, end=None):
    end = len(buf) if end is None else end
    while i < end:
        tag = buf[i]; i += 1; ln = buf[i]; i += 1
        if ln & 0x80:
            k = ln & 0x7F; ln = int.from_bytes(buf[i:i + k], "big"); i += k
        yield tag, buf[i:i + ln], i
        if tag & 0x20:  # constructed: descend
            yield from _der_iter(buf, i, i + ln)
        elif tag == 0x04 and ln and buf[i] in (0x30, 0xA0):  # OCTET STRING wrapping DER (eContent)
            try: yield from _der_iter(buf, i, i + ln)
            except Exception: pass
        i += ln

def tsr_imprint_and_time(path):
    """Return (digests_found, gen_time) for the TSTInfo inside a timestamp reply."""
    buf = open(path, "rb").read()
    octets, times = [], []
    for tag, val, _ in _der_iter(buf):
        if tag == 0x04 and len(val) in (32, 48, 64): octets.append(val.hex())
        if tag == 0x18: times.append(val.decode("ascii", "replace"))
    gt = None
    if times:
        t = times[0]  # TSTInfo genTime is the first GeneralizedTime in eContent
        m = re.match(r"(\d{4})(\d\d)(\d\d)(\d\d)(\d\d)(\d\d)", t)
        if m: gt = "%s-%s-%sT%s:%s:%sZ" % m.groups()
    return octets, gt

# ---------------------------------------------------------------- checks
def check_files(m, root):
    for f in m.get("files", []):
        p = os.path.join(root, f["path"])
        if not os.path.exists(p): rec("INTEGRITY", "file:" + f["path"], False, "missing"); continue
        got = sha256_file(p)
        rec("INTEGRITY", "file:" + f["path"], got == f["sha256"], "" if got == f["sha256"] else "sha256 %s != %s" % (got[:12], f["sha256"][:12]))
    for s in m.get("sha256sums", []):
        if isinstance(s, dict): base = os.path.join(root, s.get("base", os.path.dirname(s["file"]))); s = s["file"]
        else: base = os.path.join(root, os.path.dirname(s))
        bad = []; n = 0
        for line in open(os.path.join(root, s)):
            line = line.strip()
            if not line or line.startswith("#"): continue
            h, name = line.split(None, 1); name = name.lstrip("*"); n += 1
            p = os.path.join(base, name)
            if not os.path.exists(p): bad.append(name + " missing")
            elif sha256_file(p) != h: bad.append(name + " changed")
        rec("INTEGRITY", "sha256sums:" + s, not bad, "%d files; %s" % (n, "; ".join(bad[:5])))

def merkle_cain42(hexes):
    lv = [hashlib.sha256(b"\x00" + bytes.fromhex(h)).digest() for h in hexes]
    if not lv: return None
    while len(lv) > 1:
        lv = [hashlib.sha256(b"\x01" + lv[i] + lv[i + 1]).digest() if i + 1 < len(lv) else lv[i] for i in range(0, len(lv), 2)]
    return lv[0].hex()

def merkle_dup_raw(hexes):  # SO-4 rule: raw 32-byte leaves, odd layer duplicates its last node
    if not hexes: return hashlib.sha256(b"").hexdigest()
    lv = [bytes.fromhex(h) for h in hexes]
    while len(lv) > 1:
        if len(lv) % 2: lv.append(lv[-1])
        lv = [hashlib.sha256(lv[i] + lv[i + 1]).digest() for i in range(0, len(lv), 2)]
    return lv[0].hex()

def merkle_hexname(pairs):  # finalize rule: leaf = H(hexsha + basename) as text, nodes H(hexL + hexR) as text, odd duplicates
    lv = [hashlib.sha256((h + os.path.basename(n)).encode()).hexdigest() for h, n in pairs]
    while len(lv) > 1:
        if len(lv) % 2: lv.append(lv[-1])
        lv = [hashlib.sha256((lv[i] + lv[i + 1]).encode()).hexdigest() for i in range(0, len(lv), 2)]
    return lv[0] if lv else None

MERKLE_RULES = {"hda": lambda pairs: merkle_cain42([h for h, _ in pairs]),
                "dup-raw": lambda pairs: merkle_dup_raw([h for h, _ in pairs]),
                "hexname": merkle_hexname}

def check_merkle(m, root):
    for spec in m.get("merkle", []):
        d = json.load(open(os.path.join(root, spec["file"])))
        base = os.path.join(root, spec.get("base", "."))
        if "files" in d:
            pairs = [(e["sha256"], e["path"]) for e in d["files"]]; claimed = d.get("merkle_root")
            bad = []
            for e in d["files"]:
                p = os.path.join(base, e["path"])
                if not os.path.exists(p): bad.append(e["path"] + " missing")
                elif sha256_file(p) != e["sha256"]: bad.append(e["path"] + " changed")
            rec("INTEGRITY", "merkle-leaves:" + spec["file"], not bad, "%d leaves; %s" % (len(pairs), "; ".join(bad[:5])))
        else:  # leaves are the entries of a SHA256SUMS file, in file order
            pairs = [tuple(l.split(None, 1)) for l in open(os.path.join(root, spec["leaves_from"])) if l.strip() and not l.startswith("#")]
            pairs = [(h, n.strip()) for h, n in pairs]; claimed = d.get("root")
            if "leaf_count" in d: rec("INTEGRITY", "merkle-count:" + spec["file"], d["leaf_count"] == len(pairs), "%d v %d" % (d["leaf_count"], len(pairs)))
        rule = spec.get("rule", "hda")
        got = MERKLE_RULES[rule](pairs)
        rec("INTEGRITY", "merkle-root:" + spec["file"], got == claimed, "rule %s, %d leaves%s" % (rule, len(pairs), "" if got == claimed else "; recomputed %s" % (got or "")[:12]))

def check_timestamps(m, root):
    for t in m.get("timestamps", []):
        doc = os.path.join(root, t["document"]); tsr = os.path.join(root, t["tsr"])
        if not (os.path.exists(doc) and os.path.exists(tsr)):
            rec("INTEGRITY", "tsa:" + t["document"], False, "document or token missing"); continue
        digs, gt = tsr_imprint_and_time(tsr)
        h = sha256_file(doc)
        rec("INTEGRITY", "tsa-imprint:" + t["document"], h in digs, "token binds sha256 %s; genTime %s" % (h[:12], gt))
        for ref in t.get("must_precede", []):
            f, key = ref.split(":", 1)
            later = get_path(json.load(open(os.path.join(root, f))), key)
            rec("INTEGRITY", "tsa-order:%s<%s" % (os.path.basename(t["document"]), f), bool(gt) and gt <= later, "genTime %s, %s %s" % (gt, key, later))
        if t.get("frozen_at_field"):
            fa = get_path(json.load(open(doc)), t["frozen_at_field"])
            rec("INTEGRITY", "tsa-frozen_at:" + t["document"], bool(gt) and fa <= gt, "frozen_at %s, genTime %s" % (fa, gt))
        # signature: optional, needs openssl + CA bundle; recorded separately, never required
        ca = "/etc/ssl/certs/ca-certificates.crt"
        if shutil.which("openssl") and os.path.exists(ca):
            r = subprocess.run(["openssl", "ts", "-verify", "-data", doc, "-in", tsr, "-CAfile", ca], capture_output=True, text=True)
            rec("INTEGRITY", "tsa-signature:" + t["document"], "PASS" if "Verification: OK" in r.stdout + r.stderr else "WARN", "openssl ts -verify (optional; depends on local CA store)")
        else:
            rec("INTEGRITY", "tsa-signature:" + t["document"], "SKIP", "openssl or CA bundle not available")

def check_seeds(m, root):
    for s in m.get("seeds", []):
        listed = [int(x) for x in open(os.path.join(root, s["file"])).read().split()]
        res = json.load(open(os.path.join(root, s["results"])))
        declared = res.get(s.get("field", "seeds"))
        used = sorted({r["seed"] for r in res["rows"]}); ak = s.get("arm_key", "arm")
        ok = declared == listed and used == sorted(listed) and len(set(listed)) == len(listed)
        rec("INTEGRITY", "seeds:" + s["file"], ok, "%d seeds; declared==file %s; rows use exactly these %s" % (len(listed), declared == listed, used == sorted(listed)))
        arms = res.get("arms") or sorted({r[ak] for r in res["rows"]})
        cells = {(r[ak], r["seed"]) for r in res["rows"]}
        rec("INTEGRITY", "complete-grid:" + s["results"], len(cells) == len(res["rows"]) == len(arms) * len(listed),
            "%d rows, %d arms x %d seeds, duplicates %d" % (len(res["rows"]), len(arms), len(listed), len(res["rows"]) - len(cells)))

def rows_by(res_path, root, metric, arm_key="arm"):
    res = json.load(open(os.path.join(root, res_path)))
    out = {}
    for r in res["rows"]:
        out.setdefault(r[arm_key], {})[r["seed"]] = get_path(r, metric)
    return out

def check_claims(m, root):
    fams = {}
    for c in m.get("claims", []):
        ak = c.get("arm_key", "arm")
        tab = rows_by(c["results"], root, c["metric"], ak)
        ctab = rows_by(c["results"], root, c["control_metric"], ak) if c.get("control_metric") else tab
        a, b = tab.get(c["arm"], {}), ctab.get(c.get("control", c["arm"]), {})
        seeds = sorted(set(a) & set(b))
        if not seeds or set(a) != set(b):
            rec("SCIENCE", "claim:" + c["id"], False, "arms not paired on the same seeds"); continue
        diffs = [a[s] - b[s] for s in seeds]
        mean, ci, p = paired(diffs)
        tol = c.get("tol", 6e-5); pub = c.get("published", {})
        ok = True; notes = ["n=%d mean %+.4f CI [%.4f, %.4f] p=%.2g" % (len(seeds), mean, ci[0], ci[1], p)]
        if "mean" in pub and abs(mean - pub["mean"]) > tol: ok = False; notes.append("published mean %s differs" % pub["mean"])
        if "ci" in pub and (abs(ci[0] - pub["ci"][0]) > max(tol, 1e-3) or abs(ci[1] - pub["ci"][1]) > max(tol, 1e-3)):
            ok = False; notes.append("published CI %s differs" % pub["ci"])
        if "verdict" in c:  # recompute the decision from the preregistered rule
            sesoi = c.get("sesoi", 0.0)
            supported = ci[0] > 0 and mean >= sesoi
            want = c["verdict"] == "SUPPORTED"
            if supported != want: ok = False
            notes.append("rule: CI low>0 and mean>=%s -> %s; published %s" % (sesoi, "SUPPORTED" if supported else "NOT SUPPORTED", c["verdict"]))
        if c.get("family"): fams.setdefault(c["family"], []).append((c["id"], p))
        rec("SCIENCE", "claim:" + c["id"], ok, "; ".join(notes))
    for fam, items in fams.items():
        adj = holm([p for _, p in items])
        rec("SCIENCE", "holm:" + fam, "INFO", ", ".join("%s p_holm=%.2g" % (i, a) for (i, _), a in zip(items, adj)))

def check_compute(m, root):
    for c in m.get("compute", []):
        tab = rows_by(c["results"], root, c["row_field"])
        summ = json.load(open(os.path.join(root, c["summary_file"])))
        bad = []
        for arm, seeds in tab.items():
            mean = sum(seeds.values()) / len(seeds)
            try: pub = get_path(summ, c["summary_path"].replace("{arm}", arm))
            except (KeyError, IndexError): bad.append(arm + " absent from summary"); continue
            if abs(mean - pub) > c.get("tol", 0.051) * max(1, c.get("scale", 1)):
                bad.append("%s rows %.1f v summary %.1f" % (arm, mean, pub))
        rec("SCIENCE", "compute:" + c["id"], not bad, "; ".join(bad[:4]) or "%d arms: mean of per-seed %s equals published summary" % (len(tab), c["row_field"]))
        neg = [(a, s) for a, ss in tab.items() for s, v in ss.items() if not (isinstance(v, (int, float)) and v >= 0)]
        rec("SCIENCE", "compute-sane:" + c["id"], not neg, "%d bad values" % len(neg))

# ---------------------------------------------------------------- lineage
def gen_id(g):
    body = {k: v for k, v in g.items() if k not in ("generation_id",)}
    return hashlib.sha256(canon(body)).hexdigest()

def check_lineage(m, root):
    for L in m.get("lineage", []):
        d = json.load(open(os.path.join(root, L)))
        gens = d["generations"]; ids = {}
        for g in gens:
            ok = g.get("generation_id") == gen_id(g)
            rec("INTEGRITY", "lineage-id:%s" % g.get("name"), ok, "" if ok else "id is not the hash of the record (edited after creation?)")
            ids[g.get("generation_id")] = g
        for g in gens:
            p = g.get("parent_id")
            if p is None:
                rec("INTEGRITY", "lineage-parent:%s" % g["name"], g.get("index") == 0, "root generation")
                continue
            par = ids.get(p)
            ok = par is not None and par["index"] == g["index"] - 1 and par.get("created_at", "") <= g.get("created_at", "") \
                and par.get("lineage") == g.get("lineage")
            rec("INTEGRITY", "lineage-parent:%s" % g["name"], ok, "parent %s" % (par["name"] if par else "NOT FOUND"))
        roots = [g for g in gens if g.get("parent_id") is None]
        lineages = {g.get("lineage") for g in gens}
        rec("INTEGRITY", "lineage-roots:" + L, len(roots) == len(lineages), "%d roots for %d lineages" % (len(roots), len(lineages)))
        for g in gens:  # every gate claim must cite evidence that exists in the package
            for gate, ev in (g.get("gates") or {}).items():
                if ev.get("status") == "AWARDED":
                    missing = [e for e in ev.get("evidence", []) if not os.path.exists(os.path.join(root, e.split("#")[0]))]
                    rec("INTEGRITY", "gate-evidence:%s:%s" % (g["name"], gate), bool(ev.get("evidence")) and not missing, "missing: %s" % missing if missing else "")
            # intelligence and improver axes must be reported separately, never one merged score
            ax = g.get("axes", {})
            rec("SCIENCE", "dual-axes:%s" % g["name"], "intelligence" in ax and "improver" in ax and "combined" not in ax,
                "axes reported: %s" % sorted(ax))

# ---------------------------------------------------------------- contamination: held-out v development code
def _norm_fn(fn_node, defs, seen=None):
    """Canonical text of a function and every same-module helper it calls; local names renamed."""
    seen = seen or set()
    if fn_node.name in seen: return ""
    seen.add(fn_node.name)
    node = ast.parse(ast.unparse(fn_node)).body[0]
    if node.body and isinstance(node.body[0], ast.Expr) and isinstance(getattr(node.body[0], "value", None), ast.Constant):
        node.body = node.body[1:] or [ast.Pass()]
    local = {}
    for a in node.args.args: local.setdefault(a.arg, "v%d" % len(local))
    for n in ast.walk(node):
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store): local.setdefault(n.id, "v%d" % len(local))
    helpers = []
    class R(ast.NodeTransformer):
        def visit_Name(self, n):
            if n.id in local: return ast.copy_location(ast.Name(local[n.id], n.ctx), n)
            if n.id in defs: helpers.append(n.id)
            return n
        def visit_arg(self, n):
            n.arg = local.get(n.arg, n.arg); return n
    node = R().visit(node); node.name = "F"
    txt = ast.unparse(node)
    for h in sorted(set(helpers)):
        txt += "\n#helper\n" + _norm_fn(defs[h], defs, seen)
    return txt

def _module_tasks(path):
    tree = ast.parse(open(path).read())
    defs = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    tasks = {}
    for n in ast.walk(tree):
        if isinstance(n, ast.Dict):
            keys = [k.value if isinstance(k, ast.Constant) else None for k in n.keys]
            if "id" in keys and "fn" in keys:
                tid = n.values[keys.index("id")]; fn = n.values[keys.index("fn")]
                if isinstance(tid, ast.Constant) and isinstance(fn, ast.Name) and fn.id in defs:
                    tasks[tid.value] = fn.id
    return tree, defs, tasks

def _isolated_callable(defs, name):
    """Compile only the function defs (no imports, no module code) in an empty namespace."""
    mod = ast.Module(body=list(defs.values()), type_ignores=[])
    ns = {"__builtins__": {k: __builtins__[k] if isinstance(__builtins__, dict) else getattr(__builtins__, k)
                           for k in ("abs", "min", "max", "sum", "len", "range", "sorted", "enumerate", "zip", "any", "all",
                                     "list", "set", "dict", "tuple", "int", "float", "bool", "reversed", "map", "filter", "round")}}
    exec(compile(mod, "<isolated>", "exec"), ns)
    return ns[name]

def _probe_inputs(n=300, seed=20261217):
    rng = random.Random(seed); out = []
    for _ in range(n):
        L = rng.randint(1, 14); seq = [rng.randint(-9, 9) for _ in range(L)]
        out.append((seq, rng.randint(1, 6)))
    return out

def check_contamination(m, root):
    for c in m.get("contamination", []):
        devs = {}
        for spec in c["development"]:
            _, defs, tasks = _module_tasks(os.path.join(root, spec["module"]))
            for tid, fn in tasks.items():
                if re.search(spec.get("id_regex", ".*"), tid): devs[tid] = (defs, fn, spec["module"])
        _, hdefs, htasks = _module_tasks(os.path.join(root, c["heldout"]["module"]))
        htasks = {t: f for t, f in htasks.items() if re.search(c["heldout"].get("id_regex", ".*"), t)}
        rec("SCIENCE", "contam-scope:" + c["id"], bool(devs) and bool(htasks), "%d development tasks v %d held-out tasks" % (len(devs), len(htasks)))
        dev_norm = {t: _norm_fn(d[f], d) for t, (d, f, _) in devs.items()}
        probes = _probe_inputs(c.get("probes", 300))
        dev_beh = {}
        for t, (d, f, _) in devs.items():
            try:
                g = _isolated_callable(d, f); sig = []
                for x in probes:
                    try: sig.append(repr(g(x)))
                    except Exception as e: sig.append("E:" + type(e).__name__)
                dev_beh[t] = tuple(sig)
            except Exception as e:
                dev_beh[t] = None
        for ht, hf in sorted(htasks.items()):
            hn = _norm_fn(hdefs[hf], hdefs)
            same_code = [t for t, n in dev_norm.items() if n == hn]
            same_name = [t for t, (d, f, mod) in devs.items() if f == hf and mod == c["heldout"]["module"]]
            try:
                g = _isolated_callable(hdefs, hf); sig = []
                for x in probes:
                    try: sig.append(repr(g(x)))
                    except Exception as e: sig.append("E:" + type(e).__name__)
                sig = tuple(sig)
                informative = len(set(sig)) > 1
                same_beh = [t for t, b in dev_beh.items() if b is not None and b == sig] if informative else []
            except Exception as e:
                same_beh, informative = [], False
            bad = same_code + same_name + same_beh
            detail = "same code: %s; same behaviour on %d probes: %s" % (sorted(set(same_code + same_name)) or "none", len(probes), sorted(same_beh) or "none")
            if not informative: detail += " (probe outputs constant or errors: behaviour test uninformative)"
            rec("SCIENCE", "contam:%s:%s" % (c["id"], ht), not bad, detail)

# ---------------------------------------------------------------- status declarations
def check_status(m, root):
    for s in m.get("status_lines", []):
        txt = open(os.path.join(root, s["file"]), encoding="utf-8", errors="replace").read()
        for must in s.get("must_contain", []):
            rec("INTEGRITY", "status:%s:%s" % (s["file"], must[:20]), must in txt, "")
        for bad in s.get("must_not_contain", []):
            rec("INTEGRITY", "status-forbidden:%s:%s" % (s["file"], bad[:20]), bad not in txt, "")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("manifest"); ap.add_argument("--json"); ap.add_argument("--root")
    a = ap.parse_args()
    m = json.load(open(a.manifest))
    root = a.root or os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(a.manifest)), m.get("package_root", ".")))
    for fn in (check_files, check_merkle, check_timestamps, check_seeds, check_lineage, check_status, check_claims, check_compute, check_contamination):
        try: fn(m, root)
        except Exception as e: rec("ERROR", fn.__name__, False, "%s: %s" % (type(e).__name__, e))
    w = max(len(r[1]) for r in RESULTS) if RESULTS else 10
    for sec, cid, st, det in RESULTS:
        print("%-9s %-5s %-*s %s" % (sec, st, min(w, 70), cid, det))
    def verdict(sec):
        rs = [r for r in RESULTS if r[0] == sec]
        return "FAIL" if any(r[2] == "FAIL" for r in rs) else ("PASS" if rs else "NONE")
    err = any(r[0] == "ERROR" for r in RESULTS)
    iv, sv = verdict("INTEGRITY"), verdict("SCIENCE")
    print("\nINTEGRITY: %s   SCIENCE: %s%s" % (iv, sv, "   ERRORS: YES" if err else ""))
    print("Integrity = artifacts unchanged and consistent. It is not evidence that any claim is true.")
    if a.json:
        json.dump({"manifest": a.manifest, "manifest_sha256": sha256_file(a.manifest), "integrity": iv, "science": sv, "errors": err,
                   "checks": [dict(zip(("section", "check", "status", "detail"), r)) for r in RESULTS]}, open(a.json, "w"), indent=1)
    sys.exit(0 if iv != "FAIL" and sv != "FAIL" and not err else 1)

if __name__ == "__main__":
    main()
