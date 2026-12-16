import streamlit as st

st.set_page_config(page_title='AERONEX', layout='wide')
st.title('AERONEX')
st.caption('Intelligent Maintenance & Logistics Orchestration')
st.info('Geliştirme aşaması — sentetik veri ile karar destek prototipi.')
for name, desc in [('AeroRepeat','Arıza kayıtları analizi'),('AeroStock','Parça lojistiği'),('AeroSlot','Bakım fırsatları')]:
    st.subheader(name)
    st.write(desc)
    st.caption('Algoritma henüz entegre edilmedi.')
