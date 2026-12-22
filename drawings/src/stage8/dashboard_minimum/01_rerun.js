// size: 2000x1100
// out: images/stage8/dashboard_minimum/01_rerun.png
// Reader gets: changing the filter runs the whole script again from line 1.
highlight(985,112,590,70);
text('runs again from the top',1280,162,52);
const y=frame(60,230,640,650,'browser','localhost:8501');
text('City',130,400,44,'start'); rect(130,425,500,90); text('Hanoi',165,485,44,'start'); line(560,458,585,488); line(585,488,610,458);
text('Listings',130,620,44,'start',GREY); text('46',130,750,120,'start');
frame(840,230,1100,800,'editor','dashboard/try_it.py');
const code=['import streamlit as st','# ... the path line and connect','print("the script runs from the top")','city = st.selectbox("City", [...])','with connect(read_only=True) as con:','    count = con.execute(','        "... where city = ?", [city]','    ).fetchone()[0]','st.metric("Listings", count)'];
code.forEach((s,i)=>{text(String(i+1),895,370+i*70,36,'middle',GREY); text(s,940,370+i*70,38,'start');});
arrow([[380,424],[470,250],[640,150],[850,160],[885,325]],{stroke:BLUE,strokeWidth:4});
text('you change City',290,200,42);
signature();
