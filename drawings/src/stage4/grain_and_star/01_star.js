// size: 2000x1200
// out: images/stage4/grain_and_star/01_star.png
// Reader gets: one fact table with one row per booking sits in the middle, and each dimension joins to it on one key.
highlight(775,205,450,66);
rect(720,110,560,800,{strokeWidth:2.6});
text('fct_bookings',1000,180,56);
text('one row = one booking',1000,252,40);
line(720,290,1280,290);
[['booking_id','44'],['user_id','5'],['listing_id','2'],['created_date','01-04'],['paid_date','01-05'],['status','paid'],['nights','2'],['amount','244.26'],['revenue','244.26']].forEach(([k,v],n)=>{text(k,765,360+n*60,40,'start'); text(v,1085,360+n*60,40,'start');});
const dim=(x,y,title,rows)=>{rect(x,y,520,335); text(title,x+260,y+62,50); line(x,y+90,x+520,y+90); rows.forEach((r,i)=>text(r,x+260,y+145+i*50,36,'middle',i?GREY:INK));};
dim(40,240,'dim_listings',['listing_id  2','Rooftop Studio 2','Hanoi, North','commission 12.5']);
dim(1440,240,'dim_users',['user_id  5','one row per user','username, country','signed_up_on']);
dim(1440,740,'dim_dates',['date_day  01-04','Saturday','is_weekend  true','month_start']);
arrow([[712,450],[640,420],[568,400]],{stroke:BLUE,strokeWidth:3});
text('listing_id',640,385,38,'middle',BLUE);
arrow([[1288,400],[1360,380],[1432,380]]);
text('user_id',1360,350,38);
arrow([[1288,680],[1360,760],[1432,850]]);
text('created_date',1425,625,36);
text('or paid_date',1425,665,36);
text('each arrow:',300,760,44); text('one join on one key',300,820,44);
signature();
