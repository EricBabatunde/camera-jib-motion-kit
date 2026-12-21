"""Crop a frame with a labelled pixel grid (100 px major, 25 px minor). Reads work/frames/<clip>/sfm, falls back to bridge/.
Usage: ~/.venvs/photo/bin/python -I work/tools/crop.py <clip> <frame5> <x0> <y0> <w> <h> <scale> <out.jpg>"""
import sys,cv2,os
clip,fr,x0,y0,w,h,sc,out=sys.argv[1:9]; x0,y0,w,h=map(int,(x0,y0,w,h)); sc=float(sc)
p=f"/home/eric/projects/jcamera jib/work/frames/{clip}/sfm/{clip}_f{fr}.jpg"
p=p if os.path.exists(p) else p.replace("/sfm/","/bridge/")
c=cv2.resize(cv2.imread(p)[y0:y0+h,x0:x0+w],None,fx=sc,fy=sc)
for g in range((x0//25+1)*25,x0+w,25):
    X=int((g-x0)*sc); cv2.line(c,(X,0),(X,c.shape[0]),(0,255,255) if g%100==0 else (0,120,120),1)
    if g%100==0: cv2.putText(c,str(g),(X+2,18),0,0.55,(0,255,255),2)
for g in range((y0//25+1)*25,y0+h,25):
    Y=int((g-y0)*sc); cv2.line(c,(0,Y),(c.shape[1],Y),(255,255,0) if g%100==0 else (120,120,0),1)
    if g%100==0: cv2.putText(c,str(g),(2,Y-3),0,0.55,(255,255,0),2)
cv2.imwrite(out,c)
