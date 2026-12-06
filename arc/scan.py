# Scan Arc mainnet for one UTC day: USDC (0x3600..) Transfer + AuthorizationUsed logs and all GatewayWallet logs.
import sys,json,datetime,concurrent.futures as cf
sys.path.insert(0,'.'); from rpc import rpc, RPCS
day=sys.argv[1]
t0=int(datetime.datetime.fromisoformat(day+"T00:00:00+00:00").timestamp()); t1=t0+86400
def ts(b): return int(rpc("eth_getBlockByNumber",[hex(b),False])["timestamp"],16)
def find(t):
    lo,hi=1,int(rpc("eth_blockNumber",[]),16)
    while lo<hi:
        m=(lo+hi)//2
        if ts(m)<t: lo=m+1
        else: hi=m
    return lo
b0,b1=find(t0),find(t1)-1
print("blocks",b0,b1,file=sys.stderr)
USDC="0x3600000000000000000000000000000000000000"; GW="0x77777777dcc4d5a8b6e418fd04d8997ef11000ee"
TR="0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"; AU="0x98de503528ee59b575ef0c0a2576a82497bfc029a5685b209e9ec333479b10a5"
def get(a):
    s,e=a
    import time
    for k in range(10):
        try:
            x=rpc("eth_getLogs",[{"fromBlock":hex(s),"toBlock":hex(e),"address":[USDC,GW]}],RPCS[(k+s//1000)%len(RPCS)]); return x
        except Exception as ex:
            if k==9: print("fail",s,e,ex,file=sys.stderr); MISSING.append([s,e]); return []
            time.sleep(min(30,1.5*2**k))
R=[(s,min(s+999,b1)) for s in range(b0,b1+1,1000)]
out=[]; MISSING=[]
with cf.ThreadPoolExecutor(3) as ex:
    for L in ex.map(get,R): out+=L
json.dump({"day":day,"blocks":[b0,b1],"missing_ranges":MISSING,"logs":out},open(f"logs_{day}.json","w"))
print("logs",len(out),file=sys.stderr)
