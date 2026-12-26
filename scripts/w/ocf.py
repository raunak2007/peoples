exec(open("oc.py").read().split("\nif __name__")[0])
Zp=json.load(open('drez.json')); z=lambda s:add(*[[Zp.get(k,{}).get(q,0) for q in S] for k in s.split()])
A={'Irvine area all':((5921,5922,5923,5924),'92602 92603 92604 92606 92612 92614 92616 92617 92618 92619 92620 92623 92697 92630 92780 92782 92676 92610'),
'  Irvine N/NW, Lake Forest, Tustin':((5921,5922),'92602 92620 92630 92610 92780 92782 92676'),
'  Irvine central':((5923,),None),'  Irvine south':((5924,),None),'  Irvine central+south':((5923,5924),'92603 92604 92606 92612 92614 92616 92617 92618 92619 92623 92697'),
'NE: Yorba Linda Brea La Habra Fullerton Placentia':((5906,5907),'92821 92822 92823 92831 92832 92833 92834 92835 92836 92837 92838 92870 92871 92886 92887 92885 90631 90632 90633'),
'Little Saigon: Westminster, Garden Grove, Stanton, W Santa Ana':((5912,5913,5916),'92683 92684 92685 92840 92841 92842 92843 92844 92845 92846 90680 92703 92704'),
'Anaheim, Orange, E Santa Ana':((5909,5919,5920,5917),'92801 92802 92803 92804 92805 92806 92807 92808 92809 92814 92815 92816 92817 92865 92866 92867 92868 92869 92861 92701 92705 92706 92707'),
'Cypress, Buena Park, Seal Beach':((5908,),'90620 90621 90622 90623 90624 90630 90720 90740 90742 90743'),
'Coast: Huntington, Costa Mesa, Fountain V, Newport':((5914,5918,5925),'92646 92647 92648 92649 92626 92627 92628 92708 92728 92660 92661 92662 92663 92625 92657 92656 92637 92651 92653'),
'South: Mission Viejo, San Clemente, RSM':((5926,5927,5928),'92691 92692 92688 92694 92672 92673 92675 92677 92679 92629 92624'),
'ALL OC':(tuple(N),None)}
al=[]
for k,(ps,zz) in A.items():
    print('##',end=' '); line(k,ps); x=pu(*ps); s=x[x.LANP.isin([1970,2000,2050])]; c=x[x.LANP==2050]; f=lambda t,q:round(100*t[t.POBP==q].PWGTP.sum()/t.PWGTP.sum())
    print('     born Vietnam: %d%% of speakers, %d%% of Cantonese (n=%d); US-born %d%%'%(f(s,247),f(c,247),len(c),round(100*s[s.POBP<100].PWGTP.sum()/s.PWGTP.sum())),'| POBP values',s.POBP.nunique())
    if zz: y=z(zz); al+=[y] if k[0]!=' ' else []; go('   ',x,y,None,False)
go('ALL OC',pu(*N),add(*al),None,False)
s=d[(d.c!='06059')&d.LANP.isin([1970,2000,2050])]; print('rest of US born Vietnam',round(100*s[s.POBP==247].PWGTP.sum()/s.PWGTP.sum(),1))
a=pu(5921,5922,5923,5924); 
for n,x in(('Irvine area',a),('rest of OC',co('06059')[lambda q:~q.P.isin([605921,605922,605923,605924])])): print(n,'%.3f±%.3f n=%d'%cant(x))
