import json,sys
sys.path.insert(0,'/tmp/re/s'); from labelrule import run
lmf,w,h,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
d=json.load(open(lmf)); df=run(d,w,h); fps=30000/1001
S=[{'time':round(i/fps,3),'dt':1/fps,'label':df.label[i],'points':d.get(str(i)) or []} for i in range(len(d))]
json.dump({'aspect':w/h,'samples':S},open(out,'w'))
print(out,df.label.value_counts().head(4).to_dict())
