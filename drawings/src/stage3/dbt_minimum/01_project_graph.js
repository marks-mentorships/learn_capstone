// size: 2000x1100
// out: images/stage3/dbt_minimum/01_project_graph.png
// Reader gets: dbt builds sources, then staging, then star tables, then the mart, and bookings follow one straight path.
highlight(45,790,1915,150);                        // the bookings path
['sources (raw)','staging: views','star: tables','mart: table'].forEach((t,i)=>text(t,[230,750,1270,1760][i],90,48));
const box=(cx,cy,t,w=360)=>{rect(cx-w/2,cy-45,w,90); text(t,cx,cy+13,38);};
const ys=[220,430,640,865];
['listings','city_sheet','users','bookings'].forEach((n,i)=>box(230,ys[i],n));
['stg_listings','stg_cities','stg_users','stg_bookings'].forEach((n,i)=>box(750,ys[i],n));
box(1270,300,'dim_listings'); box(1270,500,'dim_dates'); box(1270,640,'dim_users'); box(1270,865,'fct_bookings');
rect(1570,815,380,110); text('mart_daily_revenue',1760,882,36);
ys.forEach(y=>arrow([[415,y],[490,y],[564,y]]));
arrow([[935,220],[1010,240],[1084,290]]);
arrow([[935,430],[1010,400],[1084,320]]);
arrow([[935,640],[1010,640],[1084,640]]);
arrow([[935,865],[1010,865],[1084,865]]);
arrow([[1455,300],[1620,450],[1720,808]]);
arrow([[1455,500],[1560,620],[1660,808]]);
arrow([[1455,865],[1510,866],[1562,868]]);
text('source()',490,1010,40,'middle',GREY); text('ref()',1250,1010,40,'middle',GREY);
signature();
