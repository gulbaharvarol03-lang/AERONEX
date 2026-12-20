import streamlit as st
import pandas as pd
from pathlib import Path
from modules.aerorepeat import analyze
from modules.aeroslot import load_flights, compute_turnarounds, summarize_turnarounds
from modules.slot_optimizer import optimize


def _csv_with_bom(frame: pd.DataFrame) -> bytes:
    """Encode CSV as UTF-8 with BOM so Excel preserves Turkish characters."""
    return frame.to_csv(index=False).encode("utf-8-sig")


st.set_page_config(page_title="AERONEX | Research Dashboard", page_icon="✈️", layout="wide")
lang=st.sidebar.radio("Language / Dil", ["TR","EN"], horizontal=True)
def tr(t,e):
    return t if lang=="TR" else e
st.sidebar.markdown("## AERONEX")
mode=st.sidebar.radio(tr("Çalışma alanı","Workspace"),[tr("Jüri demosu","Research demo"),tr("Canlı analiz","Live analysis")],index=0)
st.markdown("""<style>
.stApp {background: #0B1423; color: #E8F0FA;}
[data-testid="stHeader"] {background: #0B1423;}
[data-testid="stMetric"] {background: #142439; border: 1px solid #263B52; border-radius: 12px; padding: 16px;}
[data-testid="stMetricValue"] {color: #55CBEA;}
.stTabs [data-baseweb="tab-list"] {gap: 20px;}
.stTabs [data-baseweb="tab"] {padding: 12px 4px;}
.aero-hero {padding: 24px; border: 1px solid #263B52; border-radius: 16px; background: linear-gradient(120deg,#142439,#0B1423); margin-bottom: 18px;}
.aero-hero h1 {color:#E8F0FA; letter-spacing: 5px; margin:0;}
.aero-hero p {color:#8DBBD0; margin:6px 0;}
</style>
<div class="aero-hero"><p>AVIATION RESEARCH / DECISION SUPPORT</p><h1><svg width="48" height="48" viewBox="0 0 48 48" style="vertical-align:middle" aria-hidden="true"><path d="M4 40L24 5L44 40H34L24 21L14 40Z" fill="#55CBEA"/><path d="M10 30L38 30" stroke="#E8F0FA" stroke-width="3"/></svg> AERONEX</h1><p></p></div>""", unsafe_allow_html=True)
st.caption(tr("Doğru parça. Doğru uçak. Doğru yer. Doğru zaman.","Right part. Right aircraft. Right place. Right time."))
st.info(tr("Araştırma prototipi • Operasyonel bakım kararı vermez.","Research prototype • Not for operational maintenance decisions."))
if mode == tr("Jüri demosu","Research demo"):
    st.subheader(tr("Arşivlenmiş araştırma sonuçları","Archived research results"))
    st.caption("Arşivlenmiş araştırma özeti — canlı hesaplama değildir. FAA 2023–2026 ve BTS Aralık 2025 farklı kaynak dönemleridir.")
    for col, label, value in zip(st.columns(4), ["FAA bildirimi","Benzer rapor çifti","Katalog eşleşmesi","Yerde kalış aralığı"], ["253.854","68.972","386","556.335"]):
        col.metric(label,value)
    left,right=st.columns(2)
    with left:
        st.caption(tr("Yıllara göre rapor çiftleri","Report pairs by year"))
        st.bar_chart(pd.DataFrame({"Pairs":[23390,24211,21371]},index=["2024","2025","2026"]),height=230)
    with right:
        st.caption(tr("386 katalog eşleşmesinin ön filtresi","Preliminary screen of 386 catalog matches"))
        st.bar_chart(pd.DataFrame({"Rows":[257,129]},index=[tr("Ön filtreyi geçen","Passed screen"),tr("Diğer","Other")]),height=230)
    st.caption("2026 kısmi veri anlık görüntüsüdür; yıllık trend çıkarımı yapılmamalıdır.")
    st.warning("Operasyonel optimizasyona hazır kayıt: 0. Uzman doğrulaması ve gerçek görev/lojistik kanıtları eksik.")
    st.markdown("[FAA SDR](https://external.apic4e.faa.gov/sdrs/retrieve/SDR-2026.csv) · [BTS uçuş verisi](https://transtats.bts.gov/) · [Yöntem ve kılavuz](https://github.com/gulbaharvarol03-lang/AERONEX/blob/main/README.md)")
    st.stop()
st.subheader(tr("Canlı veri analizi","Live data analysis"))
if lang=="EN":
    st.caption("English navigation preview; detailed analysis controls and warnings remain in Turkish.")
st.caption("Aşağıdaki sonuçlar yalnızca bu oturumda yüklediğiniz gerçek dosyalardan hesaplanır.")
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
    if f is not None and st.button("Benzerlik analizi",disabled="repeat_result" in st.session_state):
        for key in ("repeat_result","repeat_parts","inventory_result"):
            st.session_state.pop(key,None)
        try:
            from modules.stock_link import link
            f.seek(0)
            import time
            started=time.perf_counter()
            status=st.status("AeroRepeat çalışıyor",expanded=True)
            detail=status.empty()
            bar=status.empty()
            stages={"read":"CSV okunuyor","prepare":"Kayıtlar hazırlanıyor","fit":"TF-IDF modeli eğitiliyor","transform":"Metinler sayısallaştırılıyor","compare":"Geçmiş rapor grupları karşılaştırılıyor"}
            def report_progress(stage,done,total):
                elapsed=time.perf_counter()-started
                detail.write(f"{stages[stage]} · {elapsed:.1f} sn")
                if stage=="compare" and total:
                    bar.progress(done/total,text=f"Grup taraması: {done:,}/{total:,} (%{100*done/total:.1f})")
            result=analyze(f,progress=report_progress)
            detail.write("Parça adayları çıkarılıyor; grup taraması tamamlandı.")
            f.seek(0)
            reports=pd.read_csv(f,dtype=str,low_memory=False,usecols=["OperatorControlNumber_normalized","available_at_utc","event_date","AircraftMake_normalized","AircraftSerialNumber_normalized","RegistryNNumber_normalized","JASCCode_normalized","PartNumber","ComponentPartNumber"])
            def link_progress(done,total):
                detail.write(f"Parça adayları çıkarılıyor · {time.perf_counter()-started:.1f} sn")
                if total:
                    bar.progress(done/total,text=f"Parça bağlantısı: {done:,}/{total:,} (%{100*done/total:.1f})")
            parts=link(reports,result,progress=link_progress)
            st.session_state["repeat_elapsed"]=time.perf_counter()-started
            status.update(label="Analiz tamamlandı",state="complete",expanded=False)
            st.session_state["repeat_result"]=result
            st.session_state["repeat_parts"]=parts
        except Exception as e:
            if "status" in locals():
                status.update(label="Analiz tamamlanamadı",state="error")
            st.error(str(e))
    if "repeat_result" in st.session_state:
        st.success(f"Bu oturumda hesaplanan sonuç yeniden kullanılıyor. İlk analiz: {st.session_state.get('repeat_elapsed',0):.1f} sn.")
        result=st.session_state["repeat_result"]
        parts=st.session_state["repeat_parts"]
        filtered_count=parts.attrs.get("filtered_placeholder_rows", 0)
        st.info(f"QA-002: {filtered_count} aday satırı geçersiz placeholder parça kimliği nedeniyle filtrelendi.")
        threshold=st.slider("Görüntüleme için en düşük benzerlik",0.0,1.0,0.0,0.05)
        visible=result[result.similarity.ge(threshold)]
        st.metric("Filtrelenen görünümdeki çiftler",len(visible))
        st.bar_chart(visible.groupby("submission_year").size(),height=230)
        st.dataframe(visible.head(1000),column_config={"report_id":"Rapor kimliği","prior_report_id":"Önceki rapor","submission_year":"Bildirim yılı","similarity":"Benzerlik","candidate_count":"Aday sayısı"})
        st.download_button("Sonuç CSV",result.to_csv(index=False),"repeat.csv")
        st.download_button("Geçmiş parça adayları CSV",parts.to_csv(index=False),"stock_candidates.csv")
with stock:
    st.write("Parça bildirim sıklığı stok talebi değildir.")
    f=st.file_uploader("FAA SDR CSV",type="csv",key="stock")
    import hashlib
    stock_digest=hashlib.sha256(f.getbuffer()).hexdigest() if f is not None else None
    if st.session_state.get("stock_digest") != stock_digest:
        st.session_state.pop("stock_result",None)
        st.session_state["stock_digest"]=stock_digest
    if f is not None and st.button("Parça analizi"):
        st.session_state.pop("stock_result",None)
        try:
            from modules.aerostock import analyze_parts
            f.seek(0)
            reports=pd.read_csv(f,dtype=str,low_memory=False)
            from modules.aerostock import _find_col
            if not _find_col(reports,["AircraftModel","Model","ACFT_MODEL"]) or not _find_col(reports,["JASCCode","JASC_CODE","JASC"]):
                raise ValueError("FAA SDR dosyası gerekli: uçak modeli ve JASC sütunları eksik. Tedarikçi CSV dosyasını aşağıdaki envanter alanına yükleyin.")
            result=analyze_parts(reports)
            st.session_state["stock_result"]=result
        except Exception as e:
            st.error(str(e))
    if "stock_result" in st.session_state:
        result=st.session_state["stock_result"]
        summary=result["summary"]
        st.json(summary)
        audit=result.get("filter_audit",{})
        part_filtered=audit.get("part",{}).get("rows",0)
        comp_filtered=audit.get("component",{}).get("rows",0)
        st.info(f"QA-002: Filtrelenen placeholder satırları — parça: {part_filtered}, bileşen: {comp_filtered}.")
        summary_frame=pd.DataFrame([{"metrik": key, "deger": value} for key, value in summary.items()])
        st.download_button("Özet CSV",_csv_with_bom(summary_frame),"aerostock_summary.csv")
        st.dataframe(result["by_model_jasc"])
        st.download_button("Parça grupları CSV",_csv_with_bom(result["by_model_jasc"]),"aerostock_by_model_jasc.csv")
        st.dataframe(result["by_model_jasc_component"])
        st.download_button("Bileşen grupları CSV",_csv_with_bom(result["by_model_jasc_component"]),"aerostock_by_model_jasc_component.csv")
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
        minimum=st.number_input("Görüntüleme için en az yerde kalış (dk)",min_value=0,value=0)
        st.dataframe(pairs[pairs.ground_time_min.ge(minimum)].head(1000))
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
    st.subheader("Ortak araştırma taraması — dışarıda hesaplanan sonuçlar")
    st.caption("Bu bölüm yüklenen tarama çıktısını gösterir; kaynak doğrulaması veya yeniden hesaplama yapmaz.")
    joint=st.file_uploader("Ortak tarama CSV",type="csv",key="joint_screen")
    if joint is not None:
        try:
            joint.seek(0)
            j=pd.read_csv(joint,dtype=str,keep_default_na=False)
            required={"report_id","part_identifier","identity_screen","later_intervals","optimization_ready"}
            if not required.issubset(j.columns):
                raise ValueError("Ortak tarama sütunları eksik.")
            identity=j.identity_screen.str.strip().str.lower()
            ready=j.optimization_ready.str.strip().str.lower()
            counts=pd.to_numeric(j.later_intervals,errors="raise")
            if not identity.isin(["true","false"]).all() or not ready.eq("false").all() or not counts.between(0,10**9).all() or not counts.mod(1).eq(0).all():
                raise ValueError("Geçersiz veya operasyonel olarak işaretlenmiş tarama çıktısı.")
            selected=j[identity.eq("true") & counts.gt(0)].copy()
            st.metric("Yüklenen taramadaki ortak aday satırları",len(selected))
            st.metric("Aday–aralık ilişkileri (benzersiz aralık değil)",int(counts.loc[selected.index].sum()))
            selected["optimization_ready"]=False
            st.dataframe(selected.head(1000))
            st.download_button("Ortak araştırma adayları CSV",selected.to_csv(index=False),"joint_candidates.csv")
            st.warning("Yüklenen iddialar bağımsız doğrulanmamıştır. Operasyonel atama kapalıdır.")
        except Exception as e:
            st.error(str(e))
