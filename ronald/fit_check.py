"""Check the joined head and radial thumb attachment on both hands."""
import numpy as np
from scipy.spatial import Delaunay
data=np.load("geometry.npz")
def rings(i):
    return data[f"{i}v"].reshape(-1,int(data[f"{i}k"]),3)
parts={str(data[f"{i}n"]): rings(i) for i in range(len(data.files)//7)}
assert "Neck" not in parts
head=parts["Head"]
assert np.all(np.diff(head[:,:,2],axis=0)<0)
print("Continuous head through neck, maximum ring gap in mm",np.linalg.norm(np.diff(head[106:],axis=0),axis=2).max()*1000)
for side,sign in [('L',-1),('R',1)]:
    glove=parts['Glove.'+side]
    thumb=parts['Thumb.'+side]
    axis=glove.mean(axis=1)
    ctr=thumb.mean(axis=1)
    ids=np.abs(ctr[:,None,2]-axis[None,:,2]).argmin(axis=1)
    offset=ctr-axis[ids]
    assert (offset[:,0]*sign < 0).all()
    assert offset[-1,1]>0
    # A sample on each thumb cross section must enter the hand envelope.
    inside=np.array([Delaunay(glove[j,:,:2]).find_simplex(row[:,:2])>=0 for row,j in zip(thumb,ids)])
    print(side,len(thumb),'rings, overlapping',inside.any(axis=1).sum(),'tip behind center (mm)',round(offset[-1,1]*1000))
    assert inside.any(axis=1).all()
