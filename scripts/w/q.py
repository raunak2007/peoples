import json,subprocess
N=['ZHENG','ZHANG','LIN','CHEN','WANG','LIU','HUANG','LI','YANG','ZHAO','WENG','JIANG','DONG','ZHU','XU','GAO','NI','SUN','ZHOU','LIANG','CHAN','WONG']
def get(u,p=None,t=100):
    c=['curl','-sL','-m',str(t),'-A','Mozilla/5.0','-G',u]
    for k,v in (p or {}).items(): c+=['--data-urlencode',f'{k}={v}']
    o=subprocess.run(c,capture_output=True,text=True).stdout
    try: return json.loads(o)
    except Exception: return {'err':o[:200]}
