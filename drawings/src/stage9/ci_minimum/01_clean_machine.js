// size: 2000x1100
// out: images/stage9/ci_minimum/01_clean_machine.png
// Reader gets: a pull request starts an empty machine that runs six steps; a failed test puts a cross on the pull request.
highlight(1500,795,290,130);
rect(60,330,420,300); text('pull request',270,400,52); text('mart_daily_revenue.sql',270,470,34,'middle',GREY); text('1 line changed',270,520,38,'middle',GREY);
rect(720,90,1220,880,{strokeWidth:2.4}); text('a new, empty machine',1330,160,48);
['actions/checkout@v7','astral-sh/setup-uv@v10.4.2','uv venv --python 3.12','uv pip install -r requirements.txt','uv run ruff check .','uv run pytest'].forEach((s,i)=>{
  const y=210+i*122; rect(780,y,660,90); text((i+1)+'. '+s,805,y+58,36,'start');
  if(i<5){line(1500,y+45,1522,y+68,{strokeWidth:4});line(1522,y+68,1562,y+18,{strokeWidth:4});}});
line(1525,825,1605,895,{strokeWidth:8}); line(1605,825,1525,895,{strokeWidth:8});
text('failed',1700,875,44);
arrow([[485,430],[600,330],[714,300]],{stroke:BLUE,strokeWidth:3.4});
arrow([[1520,930],[900,1040],[300,900],[270,645]]);
text('red cross on the pull request',330,720,40,'middle');
signature();
