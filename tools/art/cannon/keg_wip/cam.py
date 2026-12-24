"""The ad's camera, for pictures of 720x896 (the lower 70 % of the ad). z=0: the squad, -z: away from us; x=0: the middle of the gate."""
import math, numpy as np
F=2055.; CX=360.; CY=448.; YH=-154.; P=math.atan((CY-YH)/F); SP,CP=math.sin(P),math.cos(P)
GY=467.; GW=236.; LANE=3.; ppu=GW/LANE; H=(GY-YH)/ppu*CP; A=F*H/CP**2; D0=H*SP/CP; EZ=A/(640.-YH)-D0
def s(X,Y,Z,cam=0.):
    d=EZ-Z; w=d*CP+(H-Y)*SP; v=d*SP-(H-Y)*CP; return CX+F*(X-cam)/w, CY-F*v/w
def g(x,y,cam=0.):
    d=A/(y-YH)-D0; return (x-CX)*(d*CP+H*SP)/F+cam, EZ-d
if __name__=='__main__':
    print('pitch %.2f H %.3f EZ %.3f gate z %.3f  half slopes %.4f %.4f'%(math.degrees(P),H,EZ,g(0,GY)[1],360/F,448/F))
    import cv2
    CAM={'16.2':354.,'21.5':460.5,'28.6':476.,'46.9':None,'50.4':None}
    for t,gx in CAM.items():
        im=cv2.imread('f_%s.png'%t)
        if gx is None: continue
        cam=-(gx-CX)/ppu; S=60; X0,X1,Z0,Z1=-4.6,4.6,-24,6
        W=int((X1-X0)*S); Hh=int((Z1-Z0)*S*.6); mx=np.zeros((Hh,W),np.float32); my=mx.copy()
        for j in range(Hh):
            z=Z0+(Z1-Z0)*j/Hh
            for i in range(0,W):
                X=X0+i/S; a,b=s(X,0,z,cam); mx[j,i]=a; my[j,i]=b
        o=cv2.remap(im,mx,my,cv2.INTER_LINEAR,borderValue=(40,40,40))
        for X in range(-4,5): cv2.line(o,(int((X-X0)*S),0),(int((X-X0)*S),8),(0,255,255),2); cv2.putText(o,str(X),(int((X-X0)*S)+3,20),0,.45,(0,255,255),1)
        for z in range(-23,6): j=int((z-Z0)/(Z1-Z0)*Hh); cv2.line(o,(0,j),(8,j),(0,255,255),2); cv2.putText(o,str(z),(10,j+4),0,.4,(0,255,255),1)
        cv2.imwrite('top_%s.png'%t,o); print(t,'cam %.3f'%cam,o.shape)
