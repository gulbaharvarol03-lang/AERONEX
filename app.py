import streamlit as st
import pandas as pd
from pathlib import Path
from modules.aerorepeat import analyze
from modules.aeroslot import load_flights, compute_turnarounds, summarize_turnarounds
from modules.slot_optimizer import optimize

st.set_page_config(page_title="AERONEX", layout="wide")
st.title("AERONEX")
st.caption("Doğru parça. Doğru uçak. Doğru yer. Doğru zaman.")
st.info("Araştırma prototipi. Yalnızca gerçek kaynak verisi yükleyin. Operasyonel bakım kararı vermez.")
repeat, stock, slot = st.tabs(["AeroRepeat","AeroStock","AeroSlot"])
with repeat:
    st.write("Geçmiş rapor benzerliği; arıza teşhisi değildir.")
    f=st.file_uploader("Ön işlenmiş FAA SDR CSV",type="csv",key="repeat")
    if f and st.button("Benzerlik analizi"):
        try:
            result=analyze(f)
            st.dataframe(result)
            st.download_button("Sonuç CSV",result.to_csv(index=False),"repeat.csv")
        except Exception as e:
            st.error(str(e))
with stock:
    st.write("Parça bildirim sıklığı stok talebi değildir.")
    f=st.file_uploader("FAA SDR CSV",type="csv",key="stock")
    if f and st.button("Parça analizi"):
        try:
            from modules.aerostock import analyze_parts
            result=analyze_parts(pd.read_csv(f,low_memory=False))
            st.json(result["summary"])
            st.dataframe(result["by_model_jasc"])
            st.dataframe(result["by_model_jasc_component"])
        except Exception as e:
            st.error(str(e))
with slot:
    st.write("Gözlenen yerde kalış aralıkları, onaylı bakım penceresi değildir.")
    f=st.file_uploader("BTS uçuş CSV",type="csv",key="slot")
    if f and st.button("Yerde kalış analizi"):
        try:
            flights=load_flights(f,Path("data/reference/airport_timezones.csv"))
            pairs=compute_turnarounds(flights)
            st.json(summarize_turnarounds(pairs))
            st.dataframe(pairs.head(1000))
            st.download_button("Aralıklar CSV",pairs.to_csv(index=False),"intervals.csv")
        except Exception as e:
            st.error(str(e))
    st.warning("Doğrulanmış görev ve kaynak verisi bulunmadığından bakım ataması kapalıdır.")
    st.json(optimize([],{}))
