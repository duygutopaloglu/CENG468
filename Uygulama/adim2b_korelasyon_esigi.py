# CENG468 · Streamlit Basamak 2b: Korelasyon eşiği
#
# Çalıştırma (CENG468 klasöründe):
#     uv run streamlit run Uygulama/adim2b_korelasyon_esigi.py
#
# uv kullanmıyorsanız (Anaconda ya da başka bir Python ortamı), önce bir kez kurulum yapın,
# sonra python -m ile çalıştırın:
#     pip install streamlit pandas
#     python -m streamlit run Uygulama/adim2b_korelasyon_esigi.py
#
# Basamak 2'nin aynısı, tek farkla: korelasyon için bir alt sınır (min_kor) eklenir (defterde 4.1 bölümü).
# İki dosyayı yan yana çalıştırıp aynı film ve aynı min_ortak için sonuçları karşılaştırın.
# İkinci uygulama kendiliğinden başka bir adreste açılır (http://localhost:8502).

from pathlib import Path

import pandas as pd
import streamlit as st

st.title("Basamak 2b · Korelasyon eşiği")
st.write("Basamak 2'nin aynısı. Tek fark: korelasyonu min_kor değerinin altında kalan filmler önerilmez.")

# ---- Basamak 1'den aynen gelen kısım: veri ve puan tablosu ----
KLASOR = Path(__file__).parent
ADAYLAR = [KLASOR / "veri", KLASOR.parent / "Veri" / "movielens" / "ml-latest-small"]
VERI = next((yol for yol in ADAYLAR if (yol / "movies.csv").exists()), None)
if VERI is None:
    st.error("movies.csv ve ratings.csv bulunamadı. Uygulama/veri klasörünü ya da Veri/movielens/BENIOKU.md adımlarını kontrol edin.")
    st.stop()


@st.cache_data
def veri_yukle():
    movie = pd.read_csv(VERI / "movies.csv")
    rating = pd.read_csv(VERI / "ratings.csv")
    return movie, rating


@st.cache_data
def create_user_movie_df():
    movie, rating = veri_yukle()
    df = movie.merge(rating, how="left", on="movieId")
    comment_counts = pd.DataFrame(df["title"].value_counts())
    rare_movies = comment_counts[comment_counts["count"] <= 50].index
    common_movies = df[~df["title"].isin(rare_movies)]
    user_movie_df = common_movies.pivot_table(index=["userId"], columns=["title"], values="rating")
    return user_movie_df


user_movie_df = create_user_movie_df()


# ---- Yeni kısım ----
# H11 ürün tabanlı defterindeki item_based_recommender_v2 fonksiyonunun aynısı.
# Filmin kendisi listeden çıkar; en az min_ortak kişinin ikisini birden puanladığı filmler kalır.
def item_based_recommender_v2(movie_name, user_movie_df, min_ortak=20, n=10):
    film = user_movie_df[movie_name]
    kor = user_movie_df.corrwith(film)
    ortak = user_movie_df[film.notna()].notna().sum()
    sonuc = pd.DataFrame({"korelasyon": kor.round(3), "ortak_puanlayan": ortak})
    sonuc = sonuc[(sonuc["ortak_puanlayan"] >= min_ortak) & (sonuc.index != movie_name)]
    return sonuc.sort_values("korelasyon", ascending=False).head(n)


# v3: defterdeki v2 fonksiyonuna tek bir koşul ekliyoruz. Korelasyon en az min_kor olmalı.
# v2 "en benzer n film hangisi?" sorusunu cevaplıyordu. v3 bir de "gerçekten benzer film var mı?" diye soruyor.
# Hiçbir film koşulu geçemezse boş tablo döner: yanlış bir öneri yerine dürüst bir "yok".
def item_based_recommender_v3(movie_name, user_movie_df, min_ortak=20, min_kor=0.45, n=10):
    sonuc = item_based_recommender_v2(movie_name, user_movie_df, min_ortak=min_ortak, n=user_movie_df.shape[1])
    sonuc = sonuc[sonuc["korelasyon"] >= min_kor]
    return sonuc.head(n)


# st.selectbox açılır bir liste ekler. Listenin içinde yazarak arama da yapılabilir.
filmler = sorted(user_movie_df.columns)
secilen = st.selectbox("Film", filmler, index=filmler.index("Matrix, The (1999)"))

# Üç kaydırıcı: fonksiyonun parametreleri artık ekrandan değiştirilebiliyor.
# min_kor -1'e çekilirse v3, v2 gibi davranır: korelasyon ne olursa olsun ilk n film gelir.
sol, orta, sag = st.columns(3)
min_ortak = sol.slider("En az ortak puanlayan (min_ortak)", min_value=1, max_value=100, value=20)
min_kor = orta.slider("En düşük korelasyon (min_kor)", min_value=-1.0, max_value=1.0, value=0.45, step=0.05)
n = sag.slider("Kaç öneri?", min_value=3, max_value=20, value=10)

# Fonksiyonu çağırıyoruz; sonucu tablo ve çubuk grafik olarak gösteriyoruz.
sonuc = item_based_recommender_v3(secilen, user_movie_df, min_ortak=min_ortak, min_kor=min_kor, n=n)

st.subheader(f"\"{secilen}\" filmine benzeyenler")
if sonuc.empty:
    st.warning("Bu koşullarla yeterince benzer film yok. min_ortak ya da min_kor değerini düşürmeyi deneyin.")
else:
    if len(sonuc) < n:
        st.info(f"Koşulları geçen yalnız {len(sonuc)} film var.")
    st.dataframe(sonuc, width="stretch")
    st.bar_chart(sonuc["korelasyon"], horizontal=True)
    st.caption("Deneyin: Anchorman: The Legend of Ron Burgundy (2004) filmini seçip min_ortak'ı 43 yapın. "
               "Basamak 2'deki listeyle karşılaştırın. Sonra min_ortak'ı 20'ye indirin.")
