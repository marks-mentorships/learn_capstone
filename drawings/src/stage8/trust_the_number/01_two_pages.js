// size: 2000x1000
// out: images/stage8/trust_the_number/01_two_pages.png
// Reader gets: the same number is only usable when the page says how old it is and what it means.
highlight(1090,530,790,230);
text('the number alone',450,120,52); text('the number you can trust',1485,120,52);
frame(80,170,740,620,'browser','dashboard');
text('Homestay revenue',450,330,48); text('Revenue',450,520,40,'middle',GREY); text('$1,200,000',450,640,110);
frame(1040,170,890,620,'browser','dashboard');
text('Homestay revenue',1485,330,48);
text('Revenue',1485,405,40,'middle',GREY); text('$1,200,000',1485,505,110);
lines(['Data through 2020-03-31','Revenue counts paid bookings,','on the day they were paid.'],1485,590,44,70,'middle');
text('how old? what is in it?',450,880,46,'middle',GREY); text('both answered on the page',1485,880,46,'middle',GREY);
signature();
