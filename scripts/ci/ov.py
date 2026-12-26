S0='06085'
setx(['0608505','0608518','0608520','0608521'],'SCC Milpitas/Berryessa/East SJ','47 9 15 25 4')
setx(['0608510','0608519'],'SCC Central/N San Jose','32 0 31 31 7')
setx(['0608516','0608517'],'SCC Sunnyvale/Santa Clara','25 0 19 50 6')
setx(['0608515','0608522'],'SCC Palo Alto/MtnView','19 0 32 42 7')
setx(['0608507','0608508'],'SCC Cupertino/Saratoga/West SJ','18 1 25 42 13')
setx(['0608506','0608511','0608512'],'SCC Almaden/South SJ','14 6 17 36 26')
for k in P:
    if k[:5]=='06081':
        n=P[k][0]
        if any(q in n for q in('Daly','South San Francisco','San Bruno')): setx([k],'SMC North','88 0 2 3 7')
        elif any(q in n for q in('Burlingame','Millbrae')): setx([k],'SMC Mid','51 8 11 2 27')
        else: setx([k],'SMC South','27 0 21 52 1')
setx([k for k in P if k[:5]=='36041'],'Manhattan rest','33 2 21 29 15')
setx(['3604103'],'Manhattan Chinatown/LES','41 50 2 5 2')
