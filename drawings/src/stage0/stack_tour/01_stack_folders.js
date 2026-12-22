// size: 2000x1200
// out: images/stage0/stack_tour/01_stack_folders.png
// Reader gets: each folder of stack/ belongs to some stages, and they all meet in one database file.
highlight(1330,500,600,140);                      // the file everything reads and writes
text('stack/',90,100,52,'start');
text('stage',920,100,44,'start',GREY);
line(120,130,120,1090);
[['pipeline/','0-2, 6'],['source/','from 1'],['source_api/','from 0'],['transform/','3-5'],['dags/','7'],
 ['dashboard/','8'],['tests/','7, 9'],['checkpoints/','0-9'],['tools/','1-6'],['.github/','9'],['warehouse/','from 1']]
.forEach(([f,s],i)=>{const y=180+i*91; line(120,y,180,y); text(f,200,y+14,44,'start'); text(s,920,y+14,40,'start',GREY);});
// warehouse/ holds the file
arrow([[1100,1090],[1230,940],[1270,700],[1335,585]],{stroke:BLUE,strokeWidth:3});
rect(1345,510,570,120);
text('warehouse/homestay.duckdb',1630,585,40);
text('one database file:',1630,400,40); text('the project reads and writes it',1630,455,36,'middle',GREY);
text('(not there until a run makes it)',1630,700,34,'middle',GREY);
signature();
