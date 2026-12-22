// size: 2000x900
// out: images/stage6/reruns_and_backfills/01_start_again.png
// Reader gets: after a stopped backfill, start again from the failed day, 6 January.
highlight(290,625,1420,110);                                   // the restart command
text('backfill --from 2020-01-01 --to 2020-01-10, and the API stopped',1000,90,46);
text('January 2020',1000,175,40,'middle',GREY);
for(let d=1;d<=10;d++){
  const x=60+(d-1)*190;
  rect(x,210,170,200); text(String(d),x+85,265,48);
  if(d<6){ curve([[x+45,340],[x+75,375],[x+130,305]],{strokeWidth:5}); }
  if(d===6){ line(x+45,300,x+125,380,{stroke:BLUE,strokeWidth:6}); line(x+125,300,x+45,380,{stroke:BLUE,strokeWidth:6}); }
}
text('success',535,465,42); text('failed',1105,465,42); text('not tried',1650,465,42,'middle',GREY);
arrow([[1000,610],[1030,550],[1090,495]]);
text('backfill --from 2020-01-06 --to 2020-01-10',1000,698,48);
text('start again at the day that failed',1000,800,42);
signature();
