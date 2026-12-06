# decode GatewayWallet submitBatch txs for a day's logs file -> batches_<day>.json
import sys,json,time,concurrent.futures as cf
sys.path.insert(0,'.'); from rpc import rpc
from eth_abi import decode
day=sys.argv[1]; L=json.load(open(f"logs_{day}.json"))["logs"]
BP="0x8e9878875610f80a970e0cea1889a4c7de3012c1a52ae169d9d5d3ab2c08b670"
hs=sorted({l["transactionHash"] for l in L if l["topics"][0]==BP})
def one(h):
    for k in range(8):
        try:
            t=rpc("eth_getTransactionByHash",[h]); break
        except Exception: time.sleep(1.5*2**k)
    inp=bytes.fromhex(t["input"][10:])
    cb,sig=decode(["bytes","bytes"],inp)
    deltas,bid,dom,tok,gw=decode(["(address,int256)[]","bytes32","uint32","address","address"],cb)
    return {"tx":h,"block":int(t["blockNumber"],16),"token":tok,"deltas":[[a.lower(),v] for a,v in deltas]}
with cf.ThreadPoolExecutor(4) as ex: B=list(ex.map(one,hs))
json.dump(B,open(f"batches_{day}.json","w")); print("batches",len(B),file=sys.stderr)
