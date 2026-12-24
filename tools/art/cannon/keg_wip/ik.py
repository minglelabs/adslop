# joint angles for a bowed giant: total pitch P (hip part hp), hip drop, arm scale k, where the fist goes (x out, y up, z ahead of the feet), elbow hint
import numpy as np,sys
def pose(P,hp,drop,k,F,hint=(1,.25,0),legs=(-14,24)):
    c,s=np.cos(np.radians(P)),np.sin(np.radians(P)); y0=1.30+drop; S=np.array([.84,y0+1.34*c,1.34*s]); F=np.array(F,float); L1,L2=.64*k,.75*k; d=F-S; D=np.linalg.norm(d); D_=min(D,L1+L2-1e-3); u=d/D
    a=(L1*L1-L2*L2+D_*D_)/(2*D_); h=np.sqrt(max(0,L1*L1-a*a)); n=np.array(hint,float); n-=u*np.dot(n,u); n/=np.linalg.norm(n); E=S+u*a+n*h; up=(E-S)/L1; fo=(S+u*D_-E)/L2
    loc=lambda w:np.array([w[0],w[1]*c+w[2]*s,-w[1]*s+w[2]*c])      # world -> chest (chest pitched forward by P about x)
    up,fo=loc(up),loc(fo)
    a0=np.degrees(np.arcsin(np.clip(up[2],-1,1))); a1=np.degrees(np.arctan2(up[0],-up[1]))
    r=np.radians(-a1); x=np.cos(r)*fo[0]-np.sin(r)*fo[1]; y=np.sin(r)*fo[0]+np.cos(r)*fo[1]; z=fo[2]; t=np.radians(a0); y,z=y*np.cos(t)-z*np.sin(t),y*np.sin(t)+z*np.cos(t)
    a2=np.degrees(np.arcsin(np.clip(z,-1,1))); a3=np.degrees(np.arctan2(x,-y)); A=[round(float(v),1) for v in (a0,a1,a2,a3)]
    return [[drop,hp,0,0],[P-hp,0,0],A,A,list(legs)],'reach %.2f of %.2f shoulder %.2f %.2f'%(D,L1+L2,S[1],S[2])
if __name__=='__main__':
    for n,a in dict(b1=(62,36,-.35,1.22,(.34,.16,2.05)),b2=(72,42,-.30,1.22,(.34,.16,2.05)),b3=(55,32,-.45,1.28,(.36,.16,2.0)),b4=(66,38,-.40,1.25,(.30,.16,2.2),(1,.6,.2))).items(): print(n,pose(*a))
