import json,sys
S={'w':(1280,720,1.5),'t':(432,864,2.5),'m':(720,540,1.5)}
C=json.load(open('clips.json'));only=sys.argv[2].split(',') if len(sys.argv)>2 else C;q=sys.argv[1]=='peek';J=[]
cl=open('plays/_clean.js').read()
for n in only:
    for s in 'wtm':
        if n=='deep' and s=='m':continue
        a,b=C[n].get(s,C[n]['w']);w,h,d=S[s];j=dict(out=('pk/' if q else 'cl/')+n+'-'+s,play='c-'+n,pre=cl,clean=1,w=w,h=h,dpr=d,fps=60 if n in('boss','deep') else 30,a=a,b=b)
        if q:j.update(a=0,b=C[n].get('peek',7),every=60 if j['fps']==60 else 30,dpr=.5 if s!='t' else .7,log=2)
        else:j['every']=j['fps']//30;j['skip']=1;j['q']=97
        J.append(j)
json.dump(J,open(sys.argv[1]+'.json','w'))
