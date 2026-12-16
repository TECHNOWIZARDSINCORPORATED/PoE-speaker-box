from fplib import FP
# ---------- HanRun HR871150C ----------
f=FP("RJ45_HanRun_HR871150C_PoE_Horizontal",
 "HanRun HR871150C 10/100Base-T PoE (802.3af) magjack with LEDs, THT, tab down, pin 6 removed. Source: HanRun datasheet HR871150C, recommended PCB layout (component side view). Origin: midpoint of the 3.25 mm posts; port face 10.80 mm toward -Y.",
 "RJ45 magjack PoE HanRun HR871150C","through_hole",{"LCSC":"C19724786"})
for n in [1,2,3,4,5,7,8,9,10]:
    f.tht(n,"rect" if n==1 else "circle",(5.5-n)*1.27,8.89 if n%2 else 6.35,1.3 if n in (5,7) else 1.5,0.89,outer_only=n in (5,7))
for n,x in [(11,6.625),(12,4.085),(13,-4.085),(14,-6.625)]:
    f.tht(n,"circle",x,-4.08,1.7,1.02)
for x in (7.745,-7.745): f.tht("SH","circle",x,3.05,2.4,1.63)
for x in (-5.715,5.715): f.npth(x,0,3.25)
x0,x1,y0,y1=-8.0,8.0,-10.8,10.4
f.rect(x0,y0,x1,y1,"F.Fab",0.1)
f.line(x0-0.12,y1+0.12,x1+0.12,y1+0.12,"F.SilkS",0.12)
for xx in (x0-0.12,x1+0.12):
    f.line(xx,-6.0,xx,1.5,"F.SilkS",0.12); f.line(xx,4.6,xx,y1+0.12,"F.SilkS",0.12)
f.line(x0-1.0,y0,x1+1.0,y0,"Dwgs.User",0.1)
f.rect(x0-0.5,y0-0.5,x1+0.5,y1+0.5,"F.CrtYd",0.05)
f.text("reference","REF**",0,11.6,"F.SilkS"); f.text("value","HR871150C",0,-12.0,"F.Fab")
f.text("user","front face / board edge",0,-11.6,"Dwgs.User",0.7)
f.write("RJ45_HanRun_HR871150C_PoE_Horizontal.kicad_mod")

# ---------- SDAPO DP9900M ----------
g=FP("PoE_PD_SDAPO_DP9900M_SMD",
 "SDAPO DP9900M PoE PD module (802.3af), SMD gull-wing, 8 pads 1.25 x 4.0 mm, 2.54 mm pitch, 13.57 mm between inner pads, 14.00 mm between pad rows. Source: SDAPO DP9900 series datasheet section 4.1. Pin order counter-clockwise from pin 1 (bottom left), cross-checked against the LCSC/EasyEDA footprint for C5380105. Module height ca. 13.4 mm.",
 "PoE PD module SDAPO DP9900M","smd",{"LCSC":"C5380105"})
xs=[-9.325,-6.785,6.785,9.325]
pos={1:(xs[0],7),2:(xs[1],7),3:(xs[2],7),4:(xs[3],7),5:(xs[3],-7),6:(xs[2],-7),7:(xs[1],-7),8:(xs[0],-7)}
for n,(x,y) in pos.items(): g.smd(n,x,y,1.25,4.0)
g.rect(-10.595,-5.69,10.595,5.69,"F.Fab",0.1)
g.line(-10.7,-4.6,-10.7,4.6,"F.SilkS",0.12); g.line(10.7,-4.6,10.7,4.6,"F.SilkS",0.12)
g.line(-5.9,5.8,5.9,5.8,"F.SilkS",0.12); g.line(-5.9,-5.8,5.9,-5.8,"F.SilkS",0.12)
g.line(-10.7,9.3,-8.6,9.3,"F.SilkS",0.12)
g.rect(-11.1,-9.5,11.1,9.5,"F.CrtYd",0.05)
g.text("reference","REF**",0,0,"F.SilkS"); g.text("value","DP9900M-12V",0,2,"F.Fab")
g.text("user","+VDC",-8.05,3.6,"F.Fab",0.6); g.text("user","-VDC  ADJ",8.05,3.6,"F.Fab",0.6)
g.text("user","VIN-",-8.05,-3.6,"F.Fab",0.6); g.text("user","VIN+",8.05,-3.6,"F.Fab",0.6)
g.write("PoE_PD_SDAPO_DP9900M_SMD.kicad_mod")
print("done")

# ---------- cjiang FNR5040S ----------
h=FP("L_cjiang_FNR5040S_5.0x5.0mm",
 "cjiang FNR5040S wire-wound shielded power inductor 5.0 x 5.0 x 4.0 mm. Land pattern per cjiang FNR datasheet (a=2.3, b=1.4, c=4.2 mm).",
 "inductor cjiang FNR5040","smd",{"LCSC":"C167977"})
for n,x in ((1,-1.85),(2,1.85)): h.smd(n,x,0,1.4,4.2)
h.rect(-2.5,-2.5,2.5,2.5,"F.Fab",0.1)
h.line(-2.62,-2.62,2.62,-2.62,"F.SilkS",0.12); h.line(-2.62,2.62,2.62,2.62,"F.SilkS",0.12)
h.rect(-3.0,-3.0,3.0,3.0,"F.CrtYd",0.05)
h.text("reference","REF**",0,-3.6,"F.SilkS"); h.text("value","FNR5040S",0,3.6,"F.Fab")
h.write("L_cjiang_FNR5040S_5.0x5.0mm.kicad_mod")
print("fnr ok")

# ---------- SHOU HAN 2.54-1P TPPT (DSPV series) ----------
k=FP("SW_DIP_SHOUHAN_DSPV_1P_SMD",
 "SHOU HAN 2.54-1P TPPT 1-position SMD slide DIP switch (DSPV series). Land pattern per SHOU HAN drawing DSP-DSICXXTS-AP: pads 1.1 x 2.2 mm, 6.6 mm inner / 11.0 mm outer row distance. 25 mA 24 VDC.",
 "DIP switch SMD 1 position SHOU HAN","smd",{"LCSC":"C7421521"})
k.smd(1,0,4.4,1.1,2.2); k.smd(2,0,-4.4,1.1,2.2)
k.rect(-2.04,-3.0,2.04,3.0,"F.Fab",0.1)
k.line(-2.16,-3.12,-2.16,3.12,"F.SilkS",0.12); k.line(2.16,-3.12,2.16,3.12,"F.SilkS",0.12)
k.text("user","ON",-1.2,-2.0,"F.Fab",0.6)
k.rect(-2.5,-5.8,2.5,5.8,"F.CrtYd",0.05)
k.text("reference","REF**",0,-6.6,"F.SilkS"); k.text("value","2.54-1P TPPT",0,6.6,"F.Fab")
k.write("SW_DIP_SHOUHAN_DSPV_1P_SMD.kicad_mod")
print("dip ok")

# ---------- DORABO DB126V-5.0-4P screw terminal ----------
t=FP("TerminalBlock_DORABO_DB126V-5.0-4P_1x04_P5.00mm",
 "DORABO DB126V-5.0-4P screw terminal block, 4 poles, 5.0 mm pitch, PCB hole 1.40 mm, body 20.0 x 7.7 x 10.2 mm. Wire entry toward -Y (4.0 mm from the pin row; read from the DORABO side view, check before ordering). Source: DORABO drawing DB126V-5.0-XXP-C-P.",
 "screw terminal DORABO DB126V 5.0mm","through_hole",{"LCSC":"C717432"})
for i in range(4): t.tht(i+1,"rect" if i==0 else "circle",i*5.0,0,2.6,1.4)
t.rect(-2.5,-4.0,17.5,3.7,"F.Fab",0.1)
t.rect(-2.62,-4.12,17.62,3.82,"F.SilkS",0.12)
t.rect(-3.0,-4.5,18.0,4.2,"F.CrtYd",0.05)
t.text("user","wire entry",7.5,-3.2,"F.Fab",0.7)
t.text("reference","REF**",7.5,5.0,"F.SilkS"); t.text("value","DB126V-5.0-4P",7.5,-5.4,"F.Fab")
t.write("TerminalBlock_DORABO_DB126V-5.0-4P_1x04_P5.00mm.kicad_mod")
print("tb ok")
