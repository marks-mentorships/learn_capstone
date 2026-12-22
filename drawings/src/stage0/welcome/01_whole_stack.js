// size: 2000x1000
// out: images/stage0/welcome/01_whole_stack.png
// Reader gets: data flows from the API and three files, through DuckDB, to one table that the dashboard shows.
highlight(1305,385,325,250);                       // the one table everybody uses
// the clock above
ell(1000,120,110,110); line(1000,120,1000,82); line(1000,120,1028,132);
text('Airflow starts it every day',1080,133,44,'start');
arrow([[935,140],[600,170],[420,290]],{stroke:BLUE,strokeWidth:3});
// sources
rect(50,330,310,120); text('booking API',205,385,46); text('booking 44',205,430,36,'middle',GREY);
['listings.csv','users.csv','city_sheet.csv'].forEach((n,i)=>{rect(50,520+i*95,310,75); text(n,205,570+i*95,40);});
// warehouse
rect(440,290,1220,500,{strokeWidth:2.4});
text('homestay.duckdb',1050,755,42,'middle',GREY);
const box=(x,w,title,rows)=>{rect(x,400,w,220); text(title,x+w/2,452,46); rows.forEach((r,i)=>text(r,x+w/2,510+i*46,34,'middle',GREY));};
box(470,220,'raw',['as it','arrived']);
box(750,220,'staging',['clean','typed']);
box(1030,220,'star',['1 fact','3 dimensions']);
text('mart_daily_',1468,455,44); text('revenue',1468,503,44); rect(1310,400,315,220);
text('$1,200,000 paid',1468,575,38);
[[690,750],[970,1030],[1250,1310]].forEach(([a,b])=>arrow([[a+5,510],[(a+b)/2,508],[b-6,510]]));
text('dbt',860,360,44); text('dbt',1140,360,44); text('dbt',1468,360,44);
arrow([[362,390],[410,420],[464,470]]); arrow([[362,650],[410,610],[464,560]]);
text('Python',560,360,44);
// dashboard
rect(1720,390,230,240); text('dashboard',1835,445,44); text('Streamlit',1835,495,36,'middle',GREY);
[60,85,110].forEach((h,i)=>rect(1762+i*52,615-h,36,h,{strokeWidth:2.4}));
arrow([[1630,510],[1675,508],[1714,510]]);
text('one number for marketing and sales',1000,900,52);
signature();
