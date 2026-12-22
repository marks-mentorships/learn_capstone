// size: 2000x1000
// out: images/stage6/what_a_runner_does/01_stop_at_failure.png
// Reader gets: when load fails, transform does not run and the run log says failed.
highlight(1420,595,520,190);                                   // the failed row
const step=(x,y,name,note)=>{rect(x,y,300,150); text(name,x+150,y+72,50); text(note,x+150,y+122,36,'middle',GREY);};
const go=(x,y)=>arrow([[x+8,y],[x+45,y-2],[x+82,y]]);
text('A good day',80,90,46,'start');
step(80,140,'ingest','exit code 0'); go(380,215); step(470,140,'load','exit code 0'); go(770,215); step(860,140,'transform','exit code 0');
arrow([[1168,215],[1290,213],[1412,215]]);
text('ops.pipeline_runs',1680,130,40);
rect(1420,160,520,110); text('2020-01-08   success',1680,228,42);
line(80,400,1920,398,{stroke:GREY,strokeWidth:1.6});
text('load fails',80,500,46,'start');
step(80,610,'ingest','exit code 0'); go(380,685); step(470,610,'load','exit code 1'); step(860,610,'transform','does not run');
line(788,658,840,712,{stroke:BLUE,strokeWidth:6}); line(840,658,788,712,{stroke:BLUE,strokeWidth:6});
line(880,665,1140,665,{strokeWidth:5});
text('ops.pipeline_runs',1680,580,40);
rect(1420,630,520,110); text('2020-01-08   failed',1680,698,42);
curve([[620,775],[900,900],[1250,860],[1410,725]]); arrow([[1370,770],[1415,720]]);
text('the log records it',960,940,40);
signature();
