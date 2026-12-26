exec(open('nyz.py').read().split("\nif __name__=='__main__'")[0])
Z={'Flushing, Murray Hill, Whitestone':(407,),'Elmhurst, Corona, Jackson Heights':(403,404),'Bayside, Fresh Meadows':(408,411),'Forest Hills, Woodside, Astoria':(401,402,406),'Ridgewood, Maspeth, Middle Village':(405,),'Richmond Hill, Ozone Park, southeast Queens':(409,410,412,413,414),
'Sunset Park, Borough Park':(307,312),'Bay Ridge, Dyker Heights':(310,),'Bensonhurst, Bath Beach':(311,),'Sheepshead Bay, Coney Island, Flatbush, Canarsie':(313,314,315,317,318),'Downtown and north Brooklyn':(301,302,303,304,305,306,308,309,316)}
out={}
for k,c in Z.items():
    T,sv,ad,m=adjc(puma(c)); f=fs.foochow_share(own(c)[:8],round(ad,3)); out[k]=dict(cd=c,C=ad,F=f,moe=m,sv=sv,T=int(T),names=own(c)[:8]); print(k.ljust(50),T,'sv %.3f C %.3f±%.3f F %.3f un %.2f'%(sv,ad,m,f,1-ad-f),own(c)[:8])
json.dump(out,open('nyc_z.json','w'))
