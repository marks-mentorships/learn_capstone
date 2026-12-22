// size: 2000x1000
// out: images/stage5/data_tests/01_gate.png
// Reader gets: a bad row stops at the tests after the star, so the mart keeps yesterday's numbers.
highlight(1155,215,240,565);                       // the gate
const box=(x,title,rows)=>{rect(x,360,270,240); text(title,x+135,425,48); rows.forEach((r,i)=>text(r,x+135,490+i*50,36,'middle',GREY));};
box(70,'raw',['as it','arrived']);
box(455,'staging',['clean','typed']);
box(840,'star',['fct_bookings','dim_listings']);
[[345,450],[730,835],[1115,1190]].forEach(([a,b])=>arrow([[a+5,480],[(a+b)/2,478],[b-5,480]]));
// gate: two posts and bars
line(1215,260,1215,730,{strokeWidth:6}); line(1335,260,1335,730,{strokeWidth:6});
[330,420,510,600,680].forEach(y=>line(1215,y,1335,y,{strokeWidth:4}));
text('data tests',1275,250,46); text('FAIL 1',1275,775,44,'middle',BLUE);
rect(1530,360,400,240,{strokeLineDash:[14,10]}); text('mart_daily_revenue',1730,425,40);
text("yesterday's",1730,495,40,'middle',GREY); text('numbers',1730,545,40,'middle',GREY);
text('not rebuilt (SKIP)',1730,660,38,'middle',GREY);
arrow([[1340,480],[1430,478],[1520,480]],{strokeLineDash:[10,12]});
// the bad row
rect(700,720,400,110); text('booking 44',900,768,40); text("status 'payed'",900,812,40);
arrow([[1105,770],[1160,740],[1205,665]]);
text('the bad row is already in the star. the gate protects the mart.',1000,920,44);
signature();
