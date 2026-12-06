import json,urllib.request,sys
import os
R=os.environ.get("ARC_RPC","https://rpc.mainnet.arc.io")
def rpc(m,p):
    r=json.load(urllib.request.urlopen(urllib.request.Request(R,data=json.dumps({"jsonrpc":"2.0","id":1,"method":m,"params":p}).encode(),headers={"content-type":"application/json","user-agent":"nightshift-measure"}),timeout=60))
    if "error" in r: raise Exception(r["error"])
    return r["result"]
