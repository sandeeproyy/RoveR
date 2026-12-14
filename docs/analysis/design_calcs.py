import math
g=9.81
# --- mass
m_cad=16.644; xcg_cad=75.2
m_bat=1.5; x_bat=-150.0
m=m_cad+m_bat; xcg=(m_cad*xcg_cad+m_bat*x_bat)/m
print(f"design mass {m:.2f} kg, xcg {xcg:.1f} mm")
# --- wheel loads per side: F+M+R=W/2 ; M*151.4=R*143.9 ; 299.1F-4M-299.3R = W/2*xcg
xf,xm,xr,xb=299.1,-4.0,-299.3,-155.4
def loads(W,xc):
    H=W/2
    k=(xb-xr)/(xm-xb)  # M = k... from M*(xm-xb)=R*(xb-xr) -> M = R*(xb-xr)/(xm-xb)
    a=(xb-xr)/(xm-xb)
    # F + (a+1)R = H ; xf F + (xm a + xr) R = H xc
    A=[[1,a+1],[xf,xm*a+xr]]; B=[H,H*xc]
    det=A[0][0]*A[1][1]-A[0][1]*A[1][0]
    F=(B[0]*A[1][1]-A[0][1]*B[1])/det; R=(A[0][0]*B[1]-A[1][0]*B[0])/det
    return F,a*R,R
W=m*g
F,M,R=loads(W,xcg)
print(f"Earth 1g per wheel: front {F:.1f} N, mid {M:.1f} N, rear {R:.1f} N (sum side {F+M+R:.1f})")
F3=3*F
# --- motor
r=0.05155
for th,crr in [(30,0.10),(30,0.20),(0,0.10)]:
    T=W*(math.sin(math.radians(th))+crr*math.cos(math.radians(th)))/6*r
    print(f"slope {th} crr {crr}: {T:.3f} N.m/wheel  100rpm rated%={T/0.637*100:.0f} stall%={T/2.35*100:.0f} | 60rpm rated%={T/1.0*100:.0f} stall%={T/3.9*100:.0f}")
Tstep=F*r
print(f"100mm step front wheel torque {Tstep:.2f} N.m  -> 100rpm stall% {Tstep/2.35*100:.0f}, 60rpm stall% {Tstep/3.9*100:.0f}; 60rpm rated% {Tstep/1.0*100:.0f}")
v60=60*2*math.pi/60*r; v100=100*2*math.pi/60*r
print(f"speed 60rpm {v60:.3f} m/s, 100rpm {v100:.3f}")
# --- axle / bearings (front wheel, 3g)
for lab,Wl in [("1g",F),("3g",F3)]:
    R2=Wl*(236.5-193)/20; R1=Wl*(236.5-213)/20
    print(f"bearing loads {lab}: R(inner,t193)={R1:.0f} N, R(outer,t213)={R2:.0f} N")
D,d=25,22; Zt=math.pi*(D**4-d**4)/(32*D)
Mt=F3*(236.5-213)
print(f"tube Z={Zt:.0f} mm3, M={Mt/1000:.2f} N.m, sigma={Mt/Zt:.1f} MPa, FoS(6061-T6 276)={276/(Mt/Zt):.0f}")
bf,tf=40,6; Zf=bf*tf**2/6; Mf=F3*(236.5-184.7)
print(f"bracket face Z={Zf:.0f}, M={Mf/1000:.2f} N.m, sigma={Mf/Zf:.1f} MPa FoS={276/(Mf/Zf):.1f}")
C=4.36e3; P=F*(236.5-213)/20*1.0  # wait: outer bearing = R2? compute properly below
P=F*(236.5-193)/20
L10=(C/P)**3
print(f"61805 C=4.36kN, P(1g outer)={P:.0f} N, L10={L10:.0f} Mrev = {L10*1e6/60/60:.0f} h at 60 rpm; static C0=2.6kN vs 3g {3*P:.0f} N -> s0={2600/(3*P):.1f}")
# hub screws
for Tm,lab in [(2.35,'100rpm stall'),(3.9,'60rpm stall')]:
    Fs=Tm/(3*0.00825); tau=Fs/3.39
    print(f"hub 3xM2.5 at r8.25, {lab}: {Fs:.0f} N/screw, tau={tau:.0f} MPa vs 8.8 shear ~0.6*640=384 -> FoS {384/tau:.1f}")
# --- suspension
Ix=7.0e4; Z4040=Ix/20
xp=-10.0
Mr=F3*(xf-xp); print(f"rocker M={Mr/1000:.1f} N.m sigma={Mr/Z4040:.1f} MPa FoS(6063-T5 145)={145/(Mr/Z4040):.1f}")
Mb=3*M*(xm-xb); print(f"bogie M={Mb/1000:.1f} N.m sigma={Mb/Z4040:.1f} MPa FoS={145/(Mb/Z4040):.1f}")
Fbp=3*(M+R); A6=math.pi*3**2
print(f"bogie pivot Ø6 shoulder screw: F={Fbp:.0f} N single shear tau={Fbp/A6:.1f} MPa (A2-70 shear ~0.6*450=270) FoS={270/(Fbp/A6):.0f}")
Fside=3*W/2; Do,t=19.05,1.6; di=Do-2*t; Zp=math.pi*(Do**4-di**4)/(32*Do); Mp=Fside*45
print(f"rocker pivot pipe: F={Fside:.0f} N, M={Mp/1000:.1f} N.m, Z={Zp:.0f}, sigma={Mp/Zp:.0f} MPa FoS(steel 207)={207/(Mp/Zp):.1f}")
# --- chassis
md=3.412; Md=3*md*g*(294-xp)
Z2020=6900/10
print(f"chassis drill cantilever 3g: M={Md/1000:.1f} N.m; per bar (4 bars) {Md/4/1000:.2f} N.m sigma={Md/4/Z2020:.1f} MPa FoS={145/(Md/4/Z2020):.1f}")
# frame side bars carrying body between pivot: body other than drill ~ (5.85+0.5+1.5) kg at 3g on 4 bars, simply-supported span 450 point load mid
mb=5.847+0.495+1.5; Pm=3*mb*g; Mbar=Pm/4*450/4
print(f"side bar 3g body load: M={Mbar/1000:.2f} N.m sigma={Mbar/Z2020:.1f} MPa FoS={145/(Mbar/Z2020):.1f}")
# --- drill
Tau=0.5; om=300*2*math.pi/60; print(f"auger power {Tau*om:.1f} W at {Tau} N.m")
taus=16*1.0e3/(math.pi*10**3); print(f"auger shaft Ø10 at 1.0 N.m stall: tau={taus:.1f} MPa")
Fth=74; dm=7.0; lam=math.atan(2/(math.pi*dm)); phi=math.atan(0.2)
Tls=Fth*dm/2/1000*math.tan(lam+phi); print(f"lead screw torque at {Fth} N: {Tls:.3f} N.m (NEMA17 34mm hold ~0.28) self-lock: lambda {math.degrees(lam):.1f} < phi {math.degrees(phi):.1f}")
I=math.pi*5.5**4/64; Pcr=math.pi**2*193000*I/600**2; print(f"lead screw buckling Pcr={Pcr:.0f} N FoS={Pcr/Fth:.1f}")
Fpin=3*md*g/2; print(f"fold hinge pin Ø8 each: {Fpin:.0f} N shear tau={Fpin/(math.pi*16):.1f} MPa")
# --- power budget
eta=0.4; v=0.324
Pflat=W*0.10*v/eta; Pslope=W*(0.5+0.1*math.cos(math.radians(30)))*v/eta
Pdrive=0.8*Pflat+0.2*Pslope
Pdrill=0.5*om/0.5+10+1   # auger at 50% eff + stepper + servo
Pel=10
E=Pdrive*0.5+Pdrill*(3*7/60)+Pel*1.0+2*12*1.0*(30/3600)
print(f"P flat {Pflat:.0f} W, 30deg {Pslope:.0f} W, avg drive {Pdrive:.0f} W, drilling {Pdrill:.0f} W, electronics {Pel} W")
print(f"sortie energy {E:.1f} Wh, +30% = {E*1.3:.1f} Wh; peak current climbing {(Pslope+Pel)/11.1:.1f} A")
