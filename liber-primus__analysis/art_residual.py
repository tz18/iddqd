"""What is the fine speckle the remake lacks? Residual = high-pass(sqrt page) - high-pass(sqrt remake), insect zone. (1) correlation with the plate's own
fine detail at shifts (peak at 0,0 = plate detail survived); (2) its own neighbour correlation; (3) with a mirrored-row control. argv: plate"""
import sys; A_=list(sys.argv); sys.argv=['x',A_[1],'0','0']
exec(open('art_order_exact.py').read().split("if __name__=='__main__'")[0]); m=np.load(S+'/bl__LG.npy'); K=Q.ins.copy(); K[:12]=K[-12:]=0; K[:,:6]=K[:,-6:]=0
f=lambda a,s=1.2:np.sqrt(np.clip(a,0,255))-N.gaussian_filter(np.sqrt(np.clip(a,0,255)),s); R=f(y)-f(m); print('fine detail, share of variance: page %.3f remake %.3f residual %.3f; r(page,remake) %.3f'%(f(y)[K].var(),f(m)[K].var(),R[K].var(),c(f(y),f(m),K)))
for n,V in (('plate raw',f(X)),('plate after levels',f(lev(X)) if 'lev' in globals() else f(255*np.clip((X-44)*3.48/255,0,1)**1.24))):
    print('residual x',n,'at shifts (down rows, across cols -3..3)'); [print('   ',i,' '.join('%+.3f'%c(R,np.roll(V,(i,j),(0,1)),K) for j in range(-3,4))) for i in range(-3,4)]
    print('    control, plate shifted 20-40 px: max |r| %.3f'%max(abs(c(R,np.roll(V,(i,j),(0,1)),K)) for i in (0,7,-9) for j in (20,27,33,-22,-31)))
print('residual with itself:'); [print('   ',i,' '.join('%+.3f'%c(R,np.roll(R,(i,j),(0,1)),K) for j in range(-3,4))) for i in range(0,4)]
