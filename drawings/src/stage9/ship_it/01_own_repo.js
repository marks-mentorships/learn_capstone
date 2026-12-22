// size: 2000x900
// out: images/stage9/ship_it/01_own_repo.png
// Reader gets: stack is copied out of the course into its own repo, a fresh clone proves it, GitHub is optional.
highlight(1025,495,450,250);
rect(60,120,520,380); text('~/learn_capstone',320,180,46); rect(130,250,380,190); text('stack/',320,330,52); text('your project',320,390,36,'middle',GREY);
rect(800,200,460,240); text('~/homestay-stack',1030,280,46); text('a git repo',1030,340,38,'middle',GREY); text('branch main',1030,390,38,'middle',GREY);
arrow([[515,340],[650,310],[793,320]]); text('cp -R',660,280,40);
rect(1040,510,420,220); text('fresh clone',1250,580,48); text('ruff check   ok',1250,645,38); text('pytest   3 passed',1250,700,38);
arrow([[1100,445],[1130,480],[1150,504]],{stroke:BLUE}); text('git clone',990,490,40);
rect(1590,200,340,240); text('GitHub',1760,285,50); text('Actions runs',1760,345,36,'middle',GREY); text('optional',1760,395,36,'middle',GREY);
line(1710,130,1740,160,{strokeWidth:5}); line(1740,160,1800,95,{strokeWidth:5});
arrow([[1265,320],[1425,300],[1583,320]]); text('git push',1420,275,40);
signature();
