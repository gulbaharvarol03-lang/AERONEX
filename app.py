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
repeat, stock, slot, overview = st.tabs(["AeroRepeat","AeroStock","AeroSlot","Genel değerlendirme"])
with repeat:
    st.write("Geçmiş rapor benzerliği; arıza teşhisi değildir.")
    f=st.file_uploader("Ön işlenmiş FAA SDR CSV",type="csv",key="repeat")
    import hashlib
    repeat_digest=hashlib.sha256(f.getbuffer()).hexdigest() if f is not None else None
    if st.session_state.get("repeat_digest") != repeat_digest:
        for key in ("repeat_result","repeat_parts","inventory_result"):
            st.session_state.pop(key,None)
        st.session_state["repeat_digest"]=repeat_digest
    if f and st.button("Benzerlik analizi"):
        for key in ("repeat_result","repeat_parts","inventory_result"):
            st.session_state.pop(key,None)
        try:
            from modules.stock_link import link
            f.seek(0)
            result=analyze(f)
            f.seek(0)
            reports=pd.read_csv(f,dtype=str,low_memory=False)
            parts=link(reports,result)
            st.session_state["repeat_result"]=result
            st.session_state["repeat_parts"]=parts
        except Exception as e:
            st.error(str(e))
    if "repeat_result" in st.session_state:
        result=st.session_state["repeat_result"]
        st.dataframe(result.head(1000))
        st.download_button("Sonuç CSV",result.to_csv(index=False),"repeat.csv")
        st.download_button("Geçmiş parça adayları CSV",st.session_state["repeat_parts"].to_csv(index=False),"stock_candidates.csv")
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
    st.subheader("Tedarikçi envanteri eşleştirme")
    st.caption("Yalnızca birebir parça numarası eşleşmesi; teknik uygunluk veya stok teyidi değildir.")
    candidates=st.file_uploader("AeroRepeat geçmiş parça adayları CSV",type="csv",key="inventory_candidates")
    inventory=st.file_uploader("Tedarikçi envanteri CSV (part_number, qty, condition)",type="csv",key="inventory_source")
    import hashlib
    auto_parts=st.session_state.get("repeat_parts") if candidates is None else None
    inv_digest=tuple(hashlib.sha256(x.getbuffer()).hexdigest() if x is not None else None for x in (candidates,inventory))+(hashlib.sha256(auto_parts.to_csv(index=False).encode()).hexdigest() if auto_parts is not None else None,)
    if st.session_state.get("inventory_digest") != inv_digest:
        st.session_state.pop("inventory_result",None)
        st.session_state["inventory_digest"]=inv_digest
    if st.button("Envanteri eşleştir",disabled=(candidates is None and auto_parts is None) or inventory is None):
        st.session_state.pop("inventory_result",None)
        try:
            from modules.inventory_match import match_inventory
            inventory.seek(0)
            if candidates is not None:
                candidates.seek(0)
                c=pd.read_csv(candidates,dtype=str,keep_default_na=False)
            else:
                c=auto_parts.copy()
            i=pd.read_csv(inventory,dtype=str,keep_default_na=False)
            st.session_state["inventory_result"]=match_inventory(c,i)
        except Exception as e:
            st.error(str(e))
    if "inventory_result" in st.session_state:
        matches=st.session_state["inventory_result"]
        st.metric("Envanter eşleşme satırı",len(matches))
        st.dataframe(matches.head(1000))
        st.download_button("Envanter eşleşmeleri CSV",matches.to_csv(index=False),"inventory_matches.csv")
        st.warning("Listelenen stoklar doğrulanmamıştır. Operasyonel transfer önerisi kapalıdır.")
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

with overview:
    st.header("Araştırma sonuçları")
    st.caption("Oturumdaki bağımsız analizlerin özeti. Ortak uçak/parça/görev uygunluğu doğrulanmış değildir.")
    for key,label in [("repeat_result","Benzer rapor çiftleri"),("repeat_parts","Geçmiş parça adayları"),("inventory_result","Tedarikçi eşleşme satırları"),("slot_pairs","Gözlenen yerde kalış aralıkları")]:
        value=st.session_state.get(key)
        st.metric(label, len(value) if value is not None else "Henüz analiz yok")
    st.warning("Bakım ve lojistik ataması kapalı: doğrulanmış görev, teknik uygunluk, stok, teslimat ve kaynak kapasitesi gereklidir.")
