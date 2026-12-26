import json,glob,numpy as np
from collections import Counter,defaultdict
A=set('''WILLIAM JOHN RICHARD BRIAN MICHAEL MICAELA CODY SCOTT ANNE LISA DIANA KEVIN PEGGY ANN RUTH MAUREEN SHANNON RENEE JAMES ROBERT MARY PATRICIA THOMAS DAVID DANIEL JOSEPH EDWARD GEORGE CHARLES PAUL MARK STEVEN STEPHEN TIMOTHY PATRICK KATHLEEN KATHERINE CATHERINE MARGARET ELIZABETH SUSAN BARBARA LINDA NANCY KAREN DONNA CAROL SHARON SANDRA JANET JANE JOAN JUDITH JUDY DEBORAH DEBRA LAURA JENNIFER JESSICA AMY EMILY SARAH REBECCA MEGAN ERIN COLLEEN EILEEN SHEILA BRENDA PAMELA CHRISTINE CHRISTOPHER MATTHEW ANDREW PETER GREGORY RYAN SEAN TERRENCE TERRY GERALD DENNIS LARRY JEFFREY GARY DONALD RONALD KENNETH RAYMOND FRANK HELEN MARTHA MARIE ALICE THERESA TERESA ELLEN JEAN JOYCE BETH MARTIN BERNARD FRANCIS EUGENE KATE KATHRYN KATHY CAROLYN CHERYL HEATHER MICHELLE KIMBERLY KELLY TRACY LORI JULIE STEPHANIE NICOLE ALLISON MOLLY CAITLIN JACK TOM BILL BOB JIM MIKE DAN JOE TIM PAT CONNOR KYLE ERIC JASON ADAM BENJAMIN JACOB SAMUEL SAM ALEXANDER WALTER HAROLD RALPH ROGER CARL ALAN LAWRENCE LOUIS PHILIP PHILLIP VINCENT JACQUELINE VIRGINIA DOROTHY BETTY SHIRLEY ROSE ROSEMARY CLAIRE CHRISTINA JOANNE LYNN MELISSA VICTORIA WENDY VALERIE GAIL ROBIN CONSTANCE SUZANNE CINDY CYNTHIA DIANE DENISE BRENDAN KEITH TODD CRAIG GLENN DOUGLAS BRUCE STUART JONATHAN JOSHUA NATHAN TYLER ZACHARY AARON JUSTIN BRANDON DYLAN AUSTIN EVAN LEO HENRY MARIANNE MARIA MAURA BRIDGET NORA MARILYN FRANCES EVELYN GLORIA ANGELA ANDREA ANNA HANNAH LAUREN ABIGAIL GRACE JAN JON JEFF GREG STEVE KEN RON DON CHRIS MATT ANDY TONY ANTHONY PHYLLIS LOIS BONNIE JILL JODI STACY SHEILAH TARA'''.split())
E=json.load(open('den.json')); Z=E['zip']; H=defaultdict(set); F=glob.glob('out/*.json'); irish=0; ir=set()
by=defaultdict(lambda:defaultdict(set))
for f in F:
    y=f.split('/')[1][:4]
    for c,h,z,s,g in json.load(open(f))[1]:
        k=Z.get(z)
        if not k: continue
        if c=='R' and g in A: ir.add((h,k)); continue
        H[k].add((h,c)); by[y][k].add((h,c))
def cnt(S):
    d={}; 
    for h,c in S: d[h]='RM' if d.get(h) in('RM',) or c in'RM' else 'T'
    n=Counter(d.values()); return n['RM'],n['T']
N={k:cnt(v) for k,v in H.items()}; R0=sum(n[0] for n in N.values()); T0=sum(n[1] for n in N.values())
print(len(F),'files; US reddy',R0,'other',T0,'share %.3f'%(R0/(R0+T0)),'irish dropped',len(ir),{y:(len(v)) for y,v in by.items()})
base=R0/(R0+T0); L=[c for c,e in sorted(E['tel'].items(),key=lambda x:-x[1])[:60] if not c.startswith('09')]
sh={c:N[c][0]/sum(N[c]) for c in N if sum(N[c])>=60}
# between-county spread (beta-binomial shrink)
v=np.array([(sh[c]-base)**2-sh[c]*(1-sh[c])/sum(N[c]) for c in sh]); t2=max(np.average(v,weights=[sum(N[c]) for c in sh]),1e-5); print('true sd between counties',t2**.5,len(sh))
print('county, tel, reddy n, other n, reddy/1000 tel, index share(US=100) ±80%')
for c in sorted(L,key=lambda c:-N.get(c,(0,1))[0]/max(sum(N.get(c,(0,1))),1)):
    r,t=N.get(c,(0,0)); n=r+t
    if n<40: continue
    p=r/n; se=(p*(1-p)/n)**.5; print(f"{E['name'][c]:<20}{c} {E['tel'][c]:>6.0f} {r:>5}{t:>5} {1000*r/E['tel'][c]:>5.0f}  {100*p:>4.0f}% idx {100*p/base:>4.0f} ±{128*se/base:>3.0f}", {y:(round(100*(lambda q:q[0]/max(sum(q),1))(cnt(by[y][c])))) for y in sorted(by)})
