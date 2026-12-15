# CENG468 · Streamlit Basamak 2: Ürün tabanlı öneri
#
# Çalıştırma (CENG468 klasöründe):
#     uv run streamlit run Uygulama/adim2_urun_tabanli.py
#
# uv kullanmıyorsanız (Anaconda ya da başka bir Python ortamı), önce bir kez kurulum yapın,
# sonra python -m ile çalıştırın:
#     pip install streamlit pandas
#     python -m streamlit run Uygulama/adim2_urun_tabanli.py
#
# Bu basamakta yeni olan şey: defterde yazdığımız öneri fonksiyonunu bir arayüze bağlamak.
# Fonksiyon değişmez. Arayüz yalnız girdiyi (film, eşik) alır ve sonucu gösterir.

from pathlib import Path

import pandas as pd
import streamlit as st

st.title("Basamak 2 · Ürün tabanlı öneri")
st.write("Bir film seçin. Bu filme benzer puanlar almış filmleri listeleyelim.")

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



# st.selectbox açılır bir liste ekler. Listenin içinde yazarak arama da yapılabilir.
filmler = sorted(user_movie_df.columns)
secilen = st.selectbox("Film", filmler, index=filmler.index("Matrix, The (1999)"))

# İki kaydırıcı: fonksiyonun iki parametresi artık ekrandan değiştirilebiliyor.
sol, sag = st.columns(2)
min_ortak = sol.slider("En az ortak puanlayan (min_ortak)", min_value=1, max_value=100, value=20)
n = sag.slider("Kaç öneri?", min_value=3, max_value=20, value=10)

# Fonksiyonu çağırıyoruz; sonucu tablo ve çubuk grafik olarak gösteriyoruz.
sonuc = item_based_recommender_v2(secilen, user_movie_df, min_ortak=min_ortak, n=n)

st.subheader(f"\"{secilen}\" filmine benzeyenler")
if sonuc.empty:
    st.warning("Bu koşulla hiç film kalmadı. min_ortak değerini düşürün.")
else:
    st.dataframe(sonuc, width="stretch")
    st.bar_chart(sonuc["korelasyon"], horizontal=True)
    st.caption("Deneyin: Interstellar (2014) filmini seçip min_ortak'ı 1'e indirin. Listenin başına gelen filmlerin ortak puanlayan sayısına bakın. "
               "Sonra Anchorman: The Legend of Ron Burgundy (2004) filmini seçip min_ortak'ı 43 yapın. Korelasyon sütununa bakın.")
