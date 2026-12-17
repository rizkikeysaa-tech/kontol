import random
import streamlit as st
from data import BAB, EXP, BAHAN, KUIS

st.set_page_config(page_title="ChemBio Guide", page_icon="🧪", layout="wide")
st.markdown("""<style>
.hero{background:linear-gradient(120deg,#123c5a,#1c7c78);color:#fff;padding:2rem;border-radius:18px;margin-bottom:1rem}
.hero h1{color:#fff;margin:0}
div[data-testid="stMetric"]{border:1px solid #1c7c7855;border-radius:12px;padding:.8rem}
.stButton>button{border-radius:10px}
</style>""", unsafe_allow_html=True)

s = st.session_state
s.setdefault("aktivitas", set())
s.setdefault("skor", {})
catat = s.aktivitas.add

def pilih(key):
    bab = st.selectbox("Bab", list(BAB), key=key + "b")
    n = st.selectbox("Percobaan", list(BAB[bab]), key=key + "n",
                     format_func=lambda i: f"{i}. {EXP[i]['judul']}")
    if not EXP[n]["prinsip"]:
        st.info("Materi belum tersedia.")
    return n, EXP[n]

def home():
    st.markdown('<div class="hero"><h1>🧪 ChemBio Guide</h1>Interactive Learning Media for Bioorganic Chemistry Practicum</div>', unsafe_allow_html=True)
    a, b, c = st.columns(3)
    a.metric("Percobaan", len(EXP)); b.metric("Kuis dijawab", len(s.skor)); c.metric("Aktivitas", len(s.aktivitas))
    st.write("**Cara pakai:** pelajari di Learn, siapkan di Practice, hitung di Calculate, cek Safety, lalu uji diri di Evaluate.")

def learn():
    st.header("📘 Learn")
    q = st.text_input("Cari materi atau istilah").lower()
    if q:
        hasil = [f"- Percobaan {i}: {e['judul']}" for i, e in EXP.items() if q in str(e).lower()]
        st.markdown("\n".join(hasil) or "Tidak ditemukan. Coba kata lain.")
    n, e = pilih("l")
    catat("belajar")
    for k in ("tujuan", "prinsip"):
        if e[k]: st.subheader(k.title()); st.write(e[k])
    if e["reaksi"]: st.subheader("Reaksi"); st.code(e["reaksi"], language=None)
    with st.expander("Glosarium"):
        st.markdown("""- **Titik isoelektrik**: pH saat muatan bersih nol.
- **Denaturasi**: rusaknya struktur protein tanpa memutus ikatan peptida.
- **Gula pereduksi**: gula yang dapat mereduksi Cu²⁺.
- **Bilangan asam**: mg KOH untuk menetralkan 1 g lemak.
- **Bilangan peroksida**: meq O₂ aktif per kg lemak.""")

def practice():
    st.header("🥼 Practice")
    n, e = pilih("p")
    if e["catatan"]: st.warning(e["catatan"])
    if e["bahan"]:
        st.subheader("Checklist alat dan bahan")
        ok = [st.checkbox(x.strip(), key=f"c{n}{x}") for x in e["bahan"]]
        st.progress(sum(ok) / len(ok))
    if e["langkah"]:
        st.subheader("Prosedur")
        st.markdown("\n".join(f"{i}. {x}" for i, x in enumerate(e["langkah"], 1)))

def angka(label, nilai, fmt="%.4f"):
    return st.number_input(label, value=float(nilai), min_value=0.0, format=fmt)

def hasil(rumus, nama, nilai, satuan):
    st.latex(rumus)
    st.metric(nama, f"{nilai:.2f} {satuan}")
    st.download_button("Unduh hasil", f"{nama}: {nilai:.4f} {satuan}", "hasil.txt")
    catat("hitung")

def calculate():
    st.header("🧮 Calculate")
    jenis = st.selectbox("Kalkulator", ["Bilangan asam dan FFA", "Bilangan peroksida", "Serat kasar", "Titik isoelektrik", "Kadar protein (kurva Biuret)", "Vitamin C"])
    if jenis == "Bilangan asam dan FFA":
        V, N, m = angka("Volume KOH (mL)", 4.90), angka("Normalitas KOH", .0745), angka("Bobot sampel (g)", 3.012)
        M = angka("BM asam lemak (oleat 282, palmitat 256)", 282, "%.1f")
        if m:
            hasil(r"BA=\frac{V\,N\,56{,}1}{m}", "Bilangan asam", V*N*56.1/m, "mg KOH/g")
            st.metric("FFA", f"{V*N*M/(m*1000)*100:.2f} %")
    elif jenis == "Bilangan peroksida":
        Vs, Vb = angka("Volume tiosulfat sampel (mL)", 1.80), angka("Volume blanko (mL)", .37)
        N, m = angka("Normalitas tiosulfat", .105), angka("Bobot sampel (g)", 5.0025)
        if m: hasil(r"BP=\frac{(V_s-V_b)\,N\,1000}{m}", "Bilangan peroksida", (Vs-Vb)*N*1000/m, "meq O2/kg")
    elif jenis == "Serat kasar":
        a, b, x = angka("a: cawan + kertas sebelum (g)", 40.2361), angka("b: sesudah oven (g)", 40.6623), angka("x: bobot sampel (g)", 1.0005)
        if x: hasil(r"\%=\frac{b-a}{x}\times100", "Serat kasar", (b-a)/x*100, "%")
    elif jenis == "Titik isoelektrik":
        tipe = st.radio("Rantai samping", ["Netral", "Asam", "Basa"], horizontal=True)
        k1, k2 = angka("pKa1 (COOH)", 2.34, "%.2f"), angka("pKa2 (NH3+)", 9.60, "%.2f")
        kr = angka("pKa R", 3.86, "%.2f") if tipe != "Netral" else 0
        x, y = {"Netral": (k1, k2), "Asam": (k1, kr), "Basa": (k2, kr)}[tipe]
        hasil(r"pI=\frac{pK_a+pK_b}{2}", "pI", (x+y)/2, "")
        st.caption("Sistein dan tirosin mengikuti pola Asam.")
    elif jenis == "Kadar protein (kurva Biuret)":
        c = st.text_input("Konsentrasi standar (ppm)", "0,20,40,60,80,100".replace(",", " "))
        a = st.text_input("Absorbans (spasi, desimal titik)", "")
        As, fp = angka("Absorbans sampel", 0), angka("Faktor pengenceran", 1, "%.0f")
        try:
            X, Y = [float(v) for v in c.split()], [float(v) for v in a.split()]
            if len(X) == len(Y) > 2:
                mx, my = sum(X)/len(X), sum(Y)/len(Y)
                sxy = sum((i-mx)*(j-my) for i, j in zip(X, Y))
                sx, sy = sum((i-mx)**2 for i in X), sum((j-my)**2 for j in Y)
                m = sxy/sx; q = my-m*mx; r = sxy/(sx*sy)**.5
                st.write(f"y = {m:.5f}x + {q:.4f}, r = {r:.4f}")
                st.line_chart({"ppm": X, "A": Y}, x="ppm", y="A")
                if r < .99: st.warning("Linearitas rendah. Periksa standar dan ukur ulang.")
                hasil(r"C=\frac{A-b}{m}\times FP", "Kadar protein", (As-q)/m*fp, "ppm")
            else: st.info("Isi minimal 3 pasang data dengan jumlah yang sama.")
        except (ValueError, ZeroDivisionError):
            st.error("Data tidak bisa dihitung. Pastikan berupa angka yang bervariasi.")
    else:
        std, Vs = angka("Asam askorbat standar (mg)", 20.4), angka("Volume dye standar terkoreksi blanko (mL)", 5.05)
        V, W = angka("Volume dye sampel terkoreksi blanko (mL)", 20.6), angka("Bobot sampel (mg)", 51.3)
        Wr, et = angka("Bobot rata-rata tablet (mg)", 351.3), angka("Klaim etiket (mg)", 250)
        if Vs and W and et:
            A = V*std/(20*Vs)*10*Wr/W
            hasil(r"A=\frac{V\,a\,FP\,W_r}{W_c}", "Vitamin C per tablet", A, "mg")
            st.metric("Terhadap etiket", f"{A/et*100:.2f} %")
            st.caption("Rentang tablet umumnya 90–110%. Cek monografi farmakope.")

def safety():
    st.header("⚠️ Safety")
    st.info("APD wajib: jas lab, kacamata, sarung tangan, sepatu tertutup.")
    st.markdown("**Pertolongan pertama:** kulit atau mata kena bahan, bilas air mengalir minimal 15 menit. Terhirup, pindah ke udara segar. Tertelan, jangan paksa muntah. Segera lapor dosen atau laboran.\n\n**Limbah:** pisahkan halogen, logam berat, asam, dan basa.")
    q = st.text_input("Cari bahan").lower()
    for nama, (ghs, bahaya, aman) in BAHAN.items():
        if q in nama.lower():
            with st.expander(f"{nama} ({ghs})"):
                st.write(f"Bahaya: {bahaya}. Penanganan: {aman}.")
                st.link_button("Cari SDS di PubChem", "https://pubchem.ncbi.nlm.nih.gov/#query=" + nama.split(" /")[0].replace(" ", "%20"))
    catat("safety")

def evaluate():
    st.header("📝 Evaluate")
    bab = st.selectbox("Bab kuis", ["Semua"] + list(BAB))
    soal = [(i, k) for i, k in enumerate(KUIS) if bab in ("Semua", k[4])]
    if not soal: st.info("Belum ada soal untuk bab ini.")
    for i, (t, op, benar, alasan, _) in soal:
        j = st.radio(t, op, index=None, key=f"q{i}")
        if j:
            s.skor[i] = j == op[benar]
            (st.success if s.skor[i] else st.error)(f"Jawaban: {op[benar]}. {alasan}")
    if s.skor: st.metric("Skor sesi ini", f"{sum(s.skor.values())}/{len(s.skor)}")

def fun():
    st.header("🎮 Fun Lab Zone")
    t = st.tabs(["ChemBuddy", "Horror Story", "Molecule Talks", "Achievement", "Fortune", "Mystery Lab"])
    with t[0]:
        st.chat_message("assistant", avatar="🧪").write("Halo, aku ChemBuddy! " + ("Coba mulai dari menu Learn." if not s.aktivitas else "Keren, lanjut uji dirimu di Evaluate!"))
    with t[1]:
        j = st.radio("Budi memanaskan dietil eter dengan api bunsen. Risikonya?", ["Larutan membeku", "Kebakaran", "Tidak ada"], index=None)
        if j: st.write("**Penyebab:** uap eter sangat mudah terbakar. **Dampak:** kebakaran. **Pencegahan:** tanpa api, pakai lemari asam.")
    with t[2]:
        tokoh = {"Lipid": "Aku menyimpan energi dan tak akur dengan air.", "Amilosa": "Aku rantai glukosa α-1,4 yang cenderung lurus.", "Amilopektin": "Aku bercabang lewat ikatan α-1,6.", "Protein": "Aku tersusun dari asam amino berikatan peptida.", "Enzim": "Aku mempercepat reaksi dengan menurunkan energi aktivasi.", "Hormon": "Aku pembawa pesan kimia tubuh.", "Vitamin": "Dibutuhkan sedikit, tapi penting."}
        k = st.selectbox("Pilih karakter", tokoh)
        st.chat_message("assistant", avatar="🧬").write(tokoh[k])
    with t[3]:
        for nama, ok in {"First Explorer": "belajar" in s.aktivitas, "Safety Guardian": "safety" in s.aktivitas, "Calculation Expert": "hitung" in s.aktivitas, "Quiz Master": sum(s.skor.values()) >= 5}.items():
            st.write(("🏅 " if ok else "🔒 ") + nama)
        if len(s.aktivitas) == 3 and sum(s.skor.values()) >= 5: st.success("🏆 Lab Champion!")
    with t[4]:
        if st.button("Buka fortune"):
            st.info(random.choice(["Data jujur lebih berharga daripada data cantik.", "Kenapa atom sulit dipercaya? Mereka menyusun segalanya.", "Kasein paling mudah mengendap di sekitar pH 4,6.", "Gagal sekali berarti satu variabel lagi kamu pahami."]))
    with t[5]:
        for t_, op, b, al in [("Larutan menjadi ungu. Uji apa?", ["Biuret", "Fehling", "Akrolein"], 0, "Cu²⁺ membentuk kompleks dengan peptida."), ("Muncul bau menyengat setelah dipanaskan dengan KHSO4.", ["Salkowski", "Akrolein", "Ninhidrin"], 1, "Gliserol menjadi akrolein.")]:
            j = st.radio(t_, op, index=None)
            if j: st.write(("✅ Benar. " if j == op[b] else "❌ Belum tepat. ") + al)

def about():
    st.header("ℹ️ About")
    st.write("ChemBio Guide, media belajar praktikum Kimia Bioorganik, Politeknik AKA Bogor. Acuan: Penuntun Praktik Bioorganik. Verifikasi isi dengan diktat. Lencana dan skor hanya tersimpan selama sesi.")

MENU = {"Home": home, "Learn": learn, "Practice": practice, "Calculate": calculate, "Safety": safety, "Evaluate": evaluate, "Fun Lab Zone": fun, "About": about}
MENU[st.sidebar.radio("Menu", list(MENU))]()
