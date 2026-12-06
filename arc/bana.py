import json,collections,sys,statistics
B=json.load(open(f"batches_{sys.argv[1]}.json"))
cred=collections.Counter(); deb=collections.Counter(); sizes=collections.Counter(); n=0
for b in B:
    for a,v in b["deltas"]:
        n+=1
        if v>0: cred[a]+=v
        else: deb[a]+=-v; sizes[-v]+=1
print("batches",len(B),"deltas",n,"credited",len(cred),"debited",len(deb),"net moved $%.2f"%(sum(cred.values())/1e6))
print("debit sizes:",[(k/1e6,c) for k,c in sizes.most_common(6)])
tiny={a for a,v in deb.items() if v<=10}  # <= $0.00001 total
print("debited wallets total <= $0.00001:",len(tiny),"share of debited",round(len(tiny)/len(deb),3))
big={a:v for a,v in deb.items() if v>10}
print("debited wallets > $0.00001:",len(big),"their $ %.2f"%(sum(big.values())/1e6))
print("top credited:")
for a,v in cred.most_common(12): print(" ",a,"$%.4f"%(v/1e6))
print("credit concentration top1 %.0f%% top5 %.0f%%"%(100*cred.most_common(1)[0][1]/sum(cred.values()),100*sum(v for a,v in cred.most_common(5))/sum(cred.values())))
