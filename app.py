import streamlit as st
st.set_page_config(page_title='AERONEX', layout='wide')
st.title('AERONEX')
st.caption('Intelligent Maintenance & Logistics Orchestration')
st.info('Gerçek kaynaklara dayanan araştırma prototipi. Operasyonel bakım kararı vermez.')
for name, desc in [('AeroRepeat','Arıza kayıtları analizi'),('AeroStock','Parça bildirim analizi'),('AeroSlot','Gözlenen yerde kalış aralıkları')]:
    st.subheader(name)
    st.write(desc)
    st.caption('Algoritma henüz arayüze entegre edilmedi.')
