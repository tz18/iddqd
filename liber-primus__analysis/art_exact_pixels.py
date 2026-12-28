"""Fair test: placement FIXED, recipe fitted anew for each. exact = untouched plate pixels, whole-pixel offset; others = nearby scales,
half-pixel offset, small rotation, each at its own best position. Fitted on one half, tested on the other, both ways. argv: plate shard seconds_per_fit"""
import sys; P0,SH,SEC=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]); sys.argv=['x',P0,'1','0','3']
exec(open('art_recipe_joint.py').read().split("if __name__")[0]); sh,sec=SH,SEC; r3=np.radians(.1)
CA={'exact':[1,1,0,111,141],'half pixel down':[1,1,0,110.5,141],'half pixel across':[1,1,0,111,140.5],'one pixel up':[1,1,0,110,141],'scale 1.0065':[1.0065,1.0065,0,110.6,141],'scale 1.003':[1.003,1.003,0,110.8,141],'scale 0.997':[.997,.997,0,111,141],'rotated 0.1 deg':[1,1,r3,111,141]}
for k in list(CA)[sh::4]:
    x=place(CA[k]); o=[]
    for side in (0,1):
        rg=np.random.default_rng(sh); hf=left if side==0 else ~left; T=time.time(); b=(-9,None); n=0
        while time.time()-T<sec:
            if n<3: p={a:json.load(open(f'{S}/r74_{n+1}.json'))[a] for a in('L0','G0','T')}
            else:
                p=json.loads(json.dumps(b[1])); f=.6 if time.time()-T>sec/2 else 1.3
                for a in p:
                    for i in range(len(p[a])):
                        if rg.random()<.6: p[a][i]=float(np.clip(p[a][i]*np.exp(rg.normal(0,.15*f))+(rg.normal(0,4*f) if a=='L0' and i==0 else 0),0 if a=='L0' and i==0 else .05,150))
            p['P']=CA[k]; s=Q.sc(np.ceil(step(x,'LGS',p,LOCK[:4]+[p['T'][0]]+LOCK[5:])-2e-3),hf); n+=1; p={a:p[a] for a in('L0','G0','T')}; b=max(b,(s,p),key=lambda v:v[0])
        q=dict(b[1],P=CA[k]); m=go(q); r_=Q.parts(m,~hf); o.append((b[0],np.mean(r_),*r_)); d=dots(m,False); json.dump(q,open(f'{S}/ex_{k.replace(" ","_")}_{side}.json','w'))
    o=np.array(o).mean(0); print(f'{k:18s} fit {o[0]:.4f} test {o[1]:.4f} (insect {o[2]:.3f} detail {o[3]:.3f} paper {o[4]:.3f}) dots {float(d[0]):.3f}/{float(d[1]):.3f} {n} runs',{a:np.round(v,2).tolist() for a,v in b[1].items()},flush=True)
