// size: 2000x1100
// out: images/stage5/one_revenue_number/01_one_rule.png
// Reader gets: two private queries give two numbers, one shared mart gives one.
highlight(1225,465,590,190);                       // the one rule
text('before',480,90,56); text('after',1520,90,56);
line(1000,60,1000,1000,{strokeWidth:2,strokeLineDash:[16,14]});
const who=(cx,y,name,num)=>{rect(cx-190,y,380,150); text(name,cx,y+55,42,'middle',GREY); text(num,cx,y+125,60);};
who(260,180,'marketing (Hoa)','1.20M'); who(720,180,'sales (Bao)','1.35M');
const query=(x,a,b)=>{rect(x,500,400,170); text(a,x+200,565,36); text(b,x+200,620,36);};
query(60,'sum(amount)','paid'); query(520,'sum(amount)','paid + pending');
arrow([[260,495],[262,420],[260,340]]); arrow([[720,495],[722,420],[720,340]]);
rect(290,860,400,110); text('fct_bookings',490,930,44);
arrow([[400,855],[320,770],[262,680]]); arrow([[580,855],[660,770],[718,680]]);
who(1290,180,'marketing (Hoa)','1.20M'); who(1750,180,'sales (Bao)','1.20M');
rect(1240,480,560,160); text('mart_daily_revenue',1520,545,46); text('paid, on the day paid',1520,605,40);
arrow([[1400,475],[1330,420],[1292,340]]); arrow([[1640,475],[1710,420],[1748,340]]);
rect(1320,860,400,110); text('fct_bookings',1520,930,44);
arrow([[1520,855],[1522,750],[1520,650]]);
text('the rule is written once',1550,770,36,'start',GREY);
signature();
