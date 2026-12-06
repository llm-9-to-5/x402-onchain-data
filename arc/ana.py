import json,sys,collections,statistics
day=sys.argv[1]
L=json.load(open(f"logs_{day}.json"))["logs"]
AU="0x98de503528ee59b575ef0c0a2576a82497bfc029a5685b209e9ec333479b10a5"; TR="0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
GW="0x77777777dcc4d5a8b6e418fd04d8997ef11000ee"
au=collections.defaultdict(list); tr=collections.defaultdict(list)
for l in L:
    if l["address"].lower()!="0x3600000000000000000000000000000000000000": continue
    if l["topics"][0]==AU: au[l["transactionHash"]].append(l)
    elif l["topics"][0]==TR: tr[l["transactionHash"]].append(l)
rows=[]
for h,a in au.items():
    for t in tr[h]:
        f="0x"+t["topics"][1][-40:]; to="0x"+t["topics"][2][-40:]; v=int(t["data"],16)/1e6
        rows.append((f,to,v))
small=[r for r in rows if r[2]<=1]
print("EIP-3009 txs",len(au),"transfers",len(rows),"<=$1",len(small),"usd<=1 %.2f"%sum(r[2] for r in small),"usd all %.2f"%sum(r[2] for r in rows))
payees=collections.defaultdict(lambda:[0,0.0,set()])
for f,to,v in small: p=payees[to]; p[0]+=1; p[1]+=v; p[2].add(f)
print("payees",len(payees),"payers",len({r[0] for r in small}))
for to,(n,u,s) in sorted(payees.items(),key=lambda x:-len(x[1][2]))[:12]: print(" ",to,n,"tx $%.3f"%u,len(s),"payers", "(GW)" if to==GW else "")
print("all transfers total",sum(len(v) for v in tr.values()))
