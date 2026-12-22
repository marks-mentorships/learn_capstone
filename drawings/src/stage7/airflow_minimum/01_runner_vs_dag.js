// size: 2000x1000
// out: images/stage7/airflow_minimum/01_runner_vs_dag.png
// Reader gets: the three commands stay the same; Airflow adds a clock and retries around them.
highlight(1105,90,710,150);                       // what run_daily does not have
ell(1180,165,110,110); line(1180,165,1180,127); line(1180,165,1208,177);
text('every day at 01:00',1530,180,48);
// left: run_daily.py
text('run_daily.py',400,310,52);
rect(120,350,560,430);
['ingest','load','transform'].forEach((s,i)=>text(s,400,450+i*130,48));
[[470,540],[600,670]].forEach(([a,b])=>arrow([[400,a],[402,(a+b)/2],[400,b]]));
text('you start it by hand',400,860,42,'middle',GREY);
// right: the DAG
text('DAG homestay_daily',1420,310,52);
['ingest','load','transform'].forEach((s,i)=>{const x=840+i*400; rect(x,480,300,130); text(s,x+150,562,48);
  text('2 retries',x+150,665,40,'middle',GREY);});
[1140,1540].forEach(x=>arrow([[x+6,545],[x+50,543],[x+94,545]],{stroke:BLUE}));
text('same three commands, one per task',1400,790,44);
text('Airflow starts them, retries them, keeps the history',1400,860,40,'middle',GREY);
signature();
