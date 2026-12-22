// size: 2000x1000
// out: images/stage1/raw_layer/01_as_it_arrived.png
// Reader gets: raw.city_sheet holds exactly what the file held, mistakes included, plus a load time.
const rows=[['Hanoi','North','12.5'],['Hanio','North','12,5'],['Hanoi','North','12.5'],['Da Nang','Central','10'],['Hoi An','Central','9,5'],[' Saigon','South','11']];
const Y=i=>370+i*75;
highlight(285,422,85,52); highlight(1385,440,90,52);
text('the file',350,150,56); text('the table',1400,150,56);
frame(50,200,600,620,'editor','city_sheet.csv');
lines(['city;region;commission_pct',...rows.map(r=>r.join(';'))],100,310,38,75,'start');
arrow([[670,500],[745,485],[820,500]]); text('load',745,455,44); text('all text',745,560,38,'middle',GREY);
rect(850,200,1100,620);
text('raw.city_sheet',1400,252,42); line(850,275,1950,275); line(850,335,1950,335);
const X=[880,1100,1330,1640];
['city','region','commission_pct','_loaded_at'].forEach((h,i)=>text(h,X[i],318,36,'start',i===3?BLUE:INK));
rows.forEach((r,i)=>{r.forEach((v,j)=>text(v,j===2?1400:X[j],Y(i)+30,38,'start')); text('load time',X[3],Y(i)+30,36,'start',BLUE);});
text('the typo, the comma and the space all stay',1000,910,52);
signature();
