import json,urllib.request,os
RPCS=[x for x in os.environ.get("ARC_RPCS","https://rpc.mainnet.arc.io,https://arc.drpc.org,https://arc-rpc.publicnode.com").split(",") if x]
R=os.environ.get("ARC_RPC",RPCS[0])
def rpc(m,p,url=None):
    r=json.load(urllib.request.urlopen(urllib.request.Request(url or R,data=json.dumps({"jsonrpc":"2.0","id":1,"method":m,"params":p}).encode(),headers={"content-type":"application/json","user-agent":"nightshift-measure"}),timeout=60))
    if "error" in r: raise Exception(r["error"])
    return r["result"]
