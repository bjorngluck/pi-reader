#!/usr/bin/env python3
# Lists the clash blobs of a clash_test STL (centre and size), merging triangles that are within 0.5 mm of each other.
import re,sys
t=open(sys.argv[1]).read()
v=[tuple(map(float,m)) for m in re.findall(r'vertex\s+(\S+)\s+(\S+)\s+(\S+)',t)]
tris=[v[i:i+3] for i in range(0,len(v),3)]
boxes=[]
for tr in tris:
    lo=[min(p[k] for p in tr) for k in range(3)];hi=[max(p[k] for p in tr) for k in range(3)]
    for b in boxes:
        if all(lo[k]<=b[1][k]+0.5 and hi[k]>=b[0][k]-0.5 for k in range(3)):
            b[0]=[min(b[0][k],lo[k]) for k in range(3)];b[1]=[max(b[1][k],hi[k]) for k in range(3)];break
    else: boxes.append([lo,hi])
for b in boxes: print("x %.2f..%.2f  y %.2f..%.2f  z %.2f..%.2f"%(b[0][0],b[1][0],b[0][1],b[1][1],b[0][2],b[1][2]))
