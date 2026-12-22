// size: 2000x1000
// out: images/stage7/which_day/01_data_interval.png
// Reader gets: the run starts when its interval ends, and ds is the date where the interval starts.
highlight(350,385,600,150);                       // the data interval of one run
line(150,460,1850,462);
[[350,'10 Jan 01:00'],[950,'11 Jan 01:00'],[1550,'12 Jan 01:00']].forEach(([x,s])=>{line(x,420,x,500);text(s,x,590,44);});
text('data interval',650,360,50);
// the run, at the end of the interval
text('the run starts here',950,150,50);
arrow([[950,185],[952,290],[950,405]],{stroke:BLUE,strokeWidth:4});
// ds, at the start
arrow([[350,760],[348,700],[350,625]]);
text('ds = 2020-01-10',350,820,54);
text('the day it loads',350,880,40,'middle',GREY);
text('next interval',1250,360,42,'middle',GREY);
signature();
