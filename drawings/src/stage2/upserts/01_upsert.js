// size: 2000x1200
// out: images/stage2/upserts/01_upsert.png
// Reader gets: loading 5 January changes row 44 and adds rows, and the older 4 January version cannot undo it.
highlight(1085,335,860,90);
const table=(x,title,rows)=>{text(title,x+430,190,48); rect(x,220,860,600);
  ['booking_id','status','updated_at'].forEach((h,i)=>text(h,x+[140,400,670][i],285,40,'middle',GREY));
  line(x,315,x+860,315,{strokeWidth:2});
  rows.forEach((r,n)=>r.forEach((c,i)=>text(c,x+[140,400,670][i],390+n*80,42)));};
table(55,'raw.bookings after 4 January',[['44','pending','4 Jan 10:03'],['45','paid','4 Jan 11:11'],['...','15 more','']]);
table(1085,'after loading 5 January',[['44','paid','5 Jan 10:03'],['45','paid','4 Jan 11:11'],['...','15 more',''],['57','pending','5 Jan 06:06'],['58','pending','5 Jan 06:13'],['...','18 more new','']]);
arrow([[925,510],[1000,495],[1072,510]],{stroke:BLUE,strokeWidth:4});
rect(560,930,880,100); text('44   pending   4 Jan 10:03',1000,995,44);
text('the old version arrives again',1000,1090,44,'middle',GREY);
arrow([[1445,975],[1620,930],[1660,840]]);
line(1575,890,1655,960,{strokeWidth:6}); line(1655,890,1575,960,{strokeWidth:6});
text('older, so ignored',1690,1035,44,'middle');
signature();
