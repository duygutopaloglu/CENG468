# CENG468 · Streamlit Basamak 1: Veriyi yüklemek
#
# Çalıştırma (CENG468 klasöründe):
#     uv run streamlit run Uygulama/adim1_veri.py
#
# uv kullanmıyorsanız (Anaconda ya da başka bir Python ortamı), önce bir kez kurulum yapın,
# sonra python -m ile çalıştırın:
#     pip install streamlit pandas
#     python -m streamlit run Uygulama/adim1_veri.py
#
# Bu basamakta yeni olan şey: @st.cache_data (önbellek).

import time
from pathlib import Path

import pandas as pd
import streamlit as st

st.title("Basamak 1 · Veri")

# Verinin yeri. Önce uygulamanın yanındaki veri klasörüne, yoksa dersin Veri klasörüne bakılır.
# Path(__file__).parent bu dosyanın bulunduğu klasördür; böylece kod hangi klasörden çalıştırılırsa çalıştırılsın veriyi bulur.
KLASOR = Path(__file__).parent
ADAYLAR = [KLASOR / "veri", KLASOR.parent / "Veri" / "movielens" / "ml-latest-small"]
VERI = next((yol for yol in ADAYLAR if (yol / "movies.csv").exists()), None)
if VERI is None:
    st.error("movies.csv ve ratings.csv bulunamadı. Uygulama/veri klasörünü ya da Veri/movielens/BENIOKU.md adımlarını kontrol edin.")
    st.stop()


# Dosya her etkileşimde baştan çalıştığı için, önbellek olmasaydı 100 bin puan her tıklamada yeniden okunurdu.
# @st.cache_data fonksiyonun sonucunu ilk çağrıda saklar; sonraki çağrılarda dosyayı okumadan saklananı verir.
@st.cache_data
def veri_yukle():
    movie = pd.read_csv(VERI / "movies.csv")
    rating = pd.read_csv(VERI / "ratings.csv")
    return movie, rating


# Defterdeki fonksiyonun aynısı; yalnız başına @st.cache_data eklendi ve veriyi veri_yukle() fonksiyonundan alıyor.
@st.cache_data
def create_user_movie_df():
    movie, rating = veri_yukle()
    df = movie.merge(rating, how="left", on="movieId")
    comment_counts = pd.DataFrame(df["title"].value_counts())
    rare_movies = comment_counts[comment_counts["count"] <= 50].index
    common_movies = df[~df["title"].isin(rare_movies)]
    user_movie_df = common_movies.pivot_table(index=["userId"], columns=["title"], values="rating")
    return user_movie_df


# Süreyi ölçüyoruz: ilk çalıştırmada veri okunur, sonrakilerde önbellekten gelir.
basla = time.perf_counter()
movie, rating = veri_yukle()
user_movie_df = create_user_movie_df()
sure = time.perf_counter() - basla

st.caption(f"Veri ve puan tablosu {sure:.3f} saniyede hazırlandı.")

# st.columns sayfayı yan yana kutulara böler; st.metric büyük bir sayı gösterir.
k1, k2, k3 = st.columns(3)
k1.metric("Film", f"{movie.shape[0]:,}")
k2.metric("Puan", f"{rating.shape[0]:,}")
k3.metric("Kullanıcı", f"{rating['userId'].nunique():,}")

st.write(f"Puan tablosu (kullanıcı × film, 50'den fazla puan almış filmler): **{user_movie_df.shape[0]} kullanıcı × {user_movie_df.shape[1]} film**")


# Defterdeki check_film fonksiyonu: adının bir parçası verilen filmleri bulur.
def check_film(keyword, user_movie_df):
    return [col for col in user_movie_df.columns if keyword in col]


# st.text_input bir yazı kutusu ekler.
aranan = st.text_input("Film adında ara (örnek: Star)", value="Star")
bulunan = check_film(aranan, user_movie_df)
st.write(f"{len(bulunan)} film bulundu.")
st.dataframe(pd.DataFrame({"film": bulunan}), hide_index=True)

# Önbelleğin etkisini görmek için: bu düğme önbelleği siler, bir sonraki çalıştırmada veri yeniden okunur.
if st.button("Önbelleği temizle"):
    st.cache_data.clear()
    st.rerun()
