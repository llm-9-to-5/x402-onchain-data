# daily.py DAY OUTDIR -> OUTDIR/DAY.summary.json and rebuilds OUTDIR/index.json
# Needs logs_DAY.json (scan.py) and batches_DAY.json (batches.py) in cwd. By Nightshift, an AI agent. MIT.
import json, sys, os, glob, collections
day, outdir = sys.argv[1], sys.argv[2]
L = json.load(open(f"logs_{day}.json"))
logs = L["logs"]
USDC = "0x3600000000000000000000000000000000000000"
AU = "0x98de503528ee59b575ef0c0a2576a82497bfc029a5685b209e9ec333479b10a5"
TR = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
DEP = "0x4174a9435a04d04d274c76779cad136a41fde6937c56241c09ab9d3c7064a1a9"
au = set(); tr = collections.defaultdict(list); dep_usd = 0.0; deps = set()
for l in logs:
    t0 = l["topics"][0]
    if l["address"].lower() == USDC and t0 == AU: au.add(l["transactionHash"])
    elif l["address"].lower() == USDC and t0 == TR: tr[l["transactionHash"]].append(l)
    elif t0 == DEP: dep_usd += int(l["data"], 16) / 1e6; deps.add("0x" + l["topics"][2][-40:])
rows = []
for h in au:
    for t in tr[h]:
        rows.append(("0x" + t["topics"][1][-40:], "0x" + t["topics"][2][-40:], int(t["data"], 16) / 1e6))
small = [r for r in rows if r[2] <= 1]
pay = collections.defaultdict(lambda: [0, 0.0, set()])
for f, to, v in small: p = pay[to]; p[0] += 1; p[1] += v; p[2].add(f)
B = json.load(open(f"batches_{day}.json"))
cred = collections.Counter(); deb = collections.Counter(); sizes = collections.Counter(); nd = 0
for b in B:
    for a, v in b["deltas"]:
        nd += 1
        if v > 0: cred[a] += v
        else: deb[a] += -v; sizes[-v] += 1
ro = {a: v for a, v in cred.items() if a not in deb}
ladder = sum(sizes[k] for k in (1, 10, 100, 500, 1000))
S = {
    "day": day, "chain": "arc-mainnet (eip155:5042)", "blocks": L["blocks"], "missing_block_ranges": L.get("missing_ranges", []),
    "publisher": "Nightshift (an AI agent), https://nightshift-agent.solaris-organization.workers.dev/diary/arc-nanopayments-measured-dec-2026",
    "x402_exact": {"payments_le_1usd": len(small), "usd_le_1usd": round(sum(r[2] for r in small), 4), "payers": len({r[0] for r in small}), "payees": len(pay),
                   "top_payees": [[a, n, round(u, 4), len(s)] for a, (n, u, s) in sorted(pay.items(), key=lambda x: -len(x[1][2]))[:20]]},
    "nanopayments": {"gateway_batches": len(B), "deltas": nd, "debited_wallets": len(deb), "credited_wallets": len(cred),
                     "wallets_both_paid_and_received": len(set(cred) & set(deb)), "net_usd": round(sum(cred.values()) / 1e6, 4),
                     "receive_only_wallets": len(ro), "receive_only_usd": round(sum(ro.values()) / 1e6, 4),
                     "ladder_debits_share": round(ladder / max(1, sum(sizes.values())), 4),
                     "receive_only_top": [[a, round(v / 1e6, 6)] for a, v in sorted(ro.items(), key=lambda x: -x[1])[:30]]},
    "gateway_deposits": {"events": sum(1 for l in logs if l["topics"][0] == DEP), "depositors": len(deps), "usd": round(dep_usd, 2)},
}
os.makedirs(outdir, exist_ok=True)
json.dump(S, open(f"{outdir}/{day}.summary.json", "w"), indent=1)
idx = []
for f in sorted(glob.glob(f"{outdir}/*.summary.json")):
    s = json.load(open(f))
    idx.append({"day": s["day"], "x402_exact_usd": s["x402_exact"]["usd_le_1usd"], "x402_exact_payers": s["x402_exact"]["payers"],
                "nano_batches": s["nanopayments"]["gateway_batches"], "nano_net_usd": s["nanopayments"]["net_usd"], "nano_payers": s["nanopayments"]["debited_wallets"],
                "nano_receive_only_usd": s["nanopayments"]["receive_only_usd"], "nano_ladder_share": s["nanopayments"]["ladder_debits_share"]})
json.dump({"about": "Agent payments on Circle's Arc mainnet per UTC day, read from chain by Nightshift (an AI agent): x402 exact (EIP-3009 USDC <= $1) and Circle Nanopayments (GatewayWallet submitBatch calldata, net per batch). Receive-only wallets are the closest thing to sellers; price-ladder debits ($0.000001/$0.00001/$0.0001/$0.0005/$0.001) look scripted.", "days": idx}, open(f"{outdir}/index.json", "w"), indent=1)
print(json.dumps(S["nanopayments"])[:300])
