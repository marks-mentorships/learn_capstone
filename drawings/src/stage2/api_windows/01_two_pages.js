// size: 2000x1100
// out: images/stage2/api_windows/01_two_pages.png
// Reader gets: one day is two pages, next_page leads from the first to the second, and total says 17 rows.
highlight(805,975,400,80);
text('GET /v1/bookings?updated_from=2020-01-04&updated_to=2020-01-05',1000,90,44);
const page=(x,title,ids,cols,foot)=>{rect(x,170,720,700); text(title,x+360,240,52); line(x,275,x+720,275,{strokeWidth:2});
  ids.forEach((id,i)=>{const col=Math.floor(i/cols),row=i%cols; text('booking '+id,x+190+col*340,345+row*72,40);});
  text(foot[0],x+360,760,44); text(foot[1],x+360,825,44);};
page(60,'page=1  (10 rows)',[17,18,39,43,44,45,46,47,48,49],5,['"total": 17','"next_page": 2']);
page(1220,'page=2  (7 rows)',[50,51,52,53,54,55,56],5,['"total": 17','"next_page": null']);
arrow([[790,500],[1000,470],[1210,500]],{stroke:BLUE,strokeWidth:4});
text('next_page',1000,440,44);
text('then stop',1580,940,44,'middle',GREY);
text('10 + 7 = total: 17',1005,1030,48);
signature();
