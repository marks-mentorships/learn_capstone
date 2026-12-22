// size: 2000x1100
// out: images/stage1/safe_reloads/01_half_updated.png
// Reader gets: without a transaction a failed load leaves old and new tables mixed; with one, all three stay old.
const names=['listings','users','city_sheet'];
const X=[470,860,1250];
highlight(440,215,1150,200);                       // the mixed state
const row=(y,title,states,end,endColor)=>{
  text(title,60,y-140,52,'start');
  names.forEach((n,i)=>{rect(X[i],y-90,310,160); text(n,X[i]+155,y-25,42); text(states[i],X[i]+155,y+40,38,'middle',GREY);
    if(i<2)arrow([[X[i]+318,y-10],[X[i]+350,y-12],[X[i]+382,y-10]]);});
  text(end,1630,y+5,42,'start',endColor);
};
row(320,'no transaction',['new: 10 rows','new','old: load failed'],'mixed');
row(720,'one transaction',['old: 120 rows','old','old: load failed'],'all old');
text('rollback undoes listings and users',1020,870,44,'middle',BLUE);
text('the new files: listings.csv cut to 10 rows, city_sheet.csv missing a column',1000,975,40,'middle',GREY);
signature();
