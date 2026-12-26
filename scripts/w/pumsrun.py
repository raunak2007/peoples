import sys,glob,pandas as pd; sys.path.insert(0,'~/oss/peoples/scripts'); import cantonese_pums as c
def st(s):
    x=pd.read_pickle(f'./w/st/{s}.pkl'); return x[x.LANP.isin([1970,2000,2050])]
class E:
    def __init__(s,n):0
    def __enter__(s):return s
    def __exit__(s,*a):0
    map=staticmethod(map)
c.state_speakers=st; c.ProcessPoolExecutor=E; c.main()
