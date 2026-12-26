from m import *
ks={nm[k]:k for k in Y if k in nm}; w='Hyderabad RangaReddy Bidar Gulbarga Kalaburagi Nizamabad Mahbubnagar Medak Karimnagar Aurangabad Nanded Parbhani Hingoli Bangalore Mysore Lucknow Aligarh Moradabad Rampur Bareilly KanpurNagar Azamgarh Allahabad Varanasi Meerut Saharanpur Bhopal Patna Gaya Kishanganj MumbaiCity Thane Srinagar Delhi NewDelhi SouthDelhi WestDelhi Gurgaon Karnal'.split()
C=[c for c in ks if c.split('/')[0] in('Cook','DuPage','Alameda')]; print(C); R={}
for c in C: y=Y[ks[c]]; R[c]=y/y.sum()/mean
AL=np.array([y/y.sum()/mean for y in Y.values()])
for i,u in enumerate(U):
    if NM[u][1] in w: print(NM[u][1],NM[u][0][:12],[(round(R[c][i],2),'rank',int((AL[:,i]>R[c][i]).sum()+1), 'raw',int(Y[ks[c]][i])) for c in C])
h=[i for i,u in enumerate(U) if NM[u][1]=='Hyderabad'][0]; r=[i for i,u in enumerate(U) if NM[u][1]=='RangaReddy'][0]
q=sorted(((nm.get(k,k),round(y[h]/y[r],2)) for k,y in Y.items()),key=lambda t:-t[1]); print(q[:8],np.median([x[1] for x in q]))
