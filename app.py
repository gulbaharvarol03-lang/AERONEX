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
            result=analyze_parts(pd.read_csv(f,dtype=str,low_memory=False))
            st.json(result["summary"])
            st.dataframe(result["by_model_jasc"])
            st.dataframe(result["by_model_jasc_component"])
        except Exception as e:
            st.error(str(e))
with slot:
    import hashlib
    st.write("Gözlenen yerde kalış aralıkları, onaylı bakım penceresi değildir.")
    f=st.file_uploader("BTS uçuş CSV veya ZIP",type=["csv","zip"],key="slot")
    digest=hashlib.sha256(f.getbuffer()).hexdigest() if f is not None else None
    if st.session_state.get("slot_digest") != digest:
        st.session_state.pop("slot_pairs",None)
        st.session_state.pop("slot_audit",None)
        st.session_state["slot_digest"]=digest
    if f is not None and st.button("Yerde kalış analizi"):
        st.session_state.pop("slot_pairs",None)
        st.session_state.pop("slot_audit",None)
        try:
            f.seek(0)
            zones=Path(__file__).resolve().parent / "data/reference/airport_timezones.csv"
            if f.name.lower().endswith(".zip"):
                import zipfile
                with zipfile.ZipFile(f) as archive:
                    members=[m for m in archive.infolist() if m.filename.lower().endswith(".csv") and not m.is_dir()]
                    if len(members)!=1 or members[0].file_size>500_000_000:
                        raise ValueError("ZIP tek CSV içermeli ve açılmış CSV 500 MB altında olmalı.")
                    with archive.open(members[0]) as source:
                        flights=load_flights(source,zones)
            else:
                flights=load_flights(f,zones)
            st.session_state["slot_pairs"]=compute_turnarounds(flights)
            st.session_state["slot_audit"]=flights.attrs["audit"]
        except Exception as e:
            st.error(str(e))
    if "slot_pairs" in st.session_state:
        pairs=st.session_state["slot_pairs"]
        st.json({**st.session_state["slot_audit"],**summarize_turnarounds(pairs)})
        st.dataframe(pairs.head(1000))
        st.download_button("Aralıklar CSV",pairs.to_csv(index=False),"intervals.csv")
    st.warning("Doğrulanmış görev ve kaynak verisi bulunmadığından bakım ataması kapalıdır.")
    st.json(optimize([],{}))
