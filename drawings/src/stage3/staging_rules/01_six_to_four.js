// size: 2000x1100
// out: images/stage3/staging_rules/01_six_to_four.png
// Reader gets: six messy rows become four clean cities, and three of the rows are all Hanoi.
highlight(75,205,720,290);                         // the three rows that become Hanoi
text('raw.city_sheet (6 rows)',430,100,52); text('stg_cities (4 rows)',1545,100,52);
const L=[['Hanoi','North','12.5'],['Hanio','North','12,5'],['Hanoi','North','12.5'],['Da Nang','Central','10'],['Hoi An','Central','9,5'],["' Saigon'",'South','11']];
const R=[['Hanoi','North','12.5'],['Da Nang','Central','10.0'],['Hoi An','Central','9.5'],['Saigon','South','11.0']];
const row=(x,y,r)=>{rect(x,y-40,700,80); text(r[0],x+30,y+14,42,'start'); text(r[1],x+300,y+14,42,'start'); text(r[2],x+540,y+14,42,'start');};
const ly=i=>250+i*100+(i>2?60:0);
L.forEach((r,i)=>row(85,ly(i),r));
const ry=[350,610,710,810];
R.forEach((r,i)=>row(1195,ry[i],r));
[0,1,2].forEach(i=>arrow([[792,ly(i)],[990,(ly(i)+350)/2],[1188,350+(i-1)*14]]));
[3,4,5].forEach(i=>arrow([[792,ly(i)],[990,(ly(i)+ry[i-2])/2],[1188,ry[i-2]]]));
text('typo, comma and space fixed first,',1000,970,46); text('then distinct removes the copies',1000,1035,46);
signature();
