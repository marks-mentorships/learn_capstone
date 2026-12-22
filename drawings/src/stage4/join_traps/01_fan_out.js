// size: 2000x1100
// out: images/stage4/join_traps/01_fan_out.png
// Reader gets: one listing that matches three sheet rows becomes three rows, and its revenue is counted three times.
highlight(1335,890,560,90);
const box=(x,y,w,s,sub)=>{rect(x,y,w,135); text(s,x+w/2,y+55,40); if(sub) text(sub,x+w/2,y+105,34,'middle',GREY);};
text('1 listing',300,130,52);
text('3 sheet rows for Hanoi',1000,130,52);
text('3 result rows',1635,130,52);
box(60,450,480,'listing 2   Hanoi','booking 44, revenue 244.26');
box(760,220,480,'Hanoi ; North ; 12.5');
box(760,450,480,'Hanio ; North ; 12,5','Hanoi after cleaning');
box(760,680,480,'Hanoi ; North ; 12.5');
[220,450,680].forEach((y,i)=>{
  arrow([[548,505],[650,(505+y+55)/2],[752,y+55]]);
  arrow([[1248,y+55],[1310,y+55],[1372,y+55]]);
  box(1380,y,510,'listing 2    244.26');
});
text('should be 244.26',300,935,46,'middle',GREY);
text('sum is now 732.78',1615,950,56,'middle',BLUE);
text('no error message',1000,950,46);
signature();
