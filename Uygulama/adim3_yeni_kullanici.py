# CENG468 · Streamlit Basamak 3: Yeni kullanıcı
#
# Çalıştırma (CENG468 klasöründe):
#     uv run streamlit run Uygulama/adim3_yeni_kullanici.py
#
# uv kullanmıyorsanız (Anaconda ya da başka bir Python ortamı), önce bir kez kurulum yapın,
# sonra python -m ile çalıştırın:
#     pip install streamlit pandas
#     python -m streamlit run Uygulama/adim3_yeni_kullanici.py
#
# Bu basamakta yeni olan şey: sistemde hiç kaydı olmayan biri 10 filme puan verir ve
# kullanıcı tabanlı yöntem ona öneri yapar. Yeni Streamlit öğesi st.form: puanlar tek tek değil,
# düğmeye basınca birlikte gönderilir.

from pathlib import Path

import pandas as pd
import streamlit as st

st.title("Basamak 3 · Sen puanla, sana önerelim")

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


movie, rating = veri_yukle()
user_movie_df = create_user_movie_df()


# ---- Yeni kısım 1: yeni kullanıcıya hangi filmleri soracağız? ----
# En çok puanlanan 10 film. Neden? Yeni kullanıcının bu filmleri izlemiş olma olasılığı yüksek,
# ve bu filmleri izlemiş çok sayıda kullanıcı var: ortak film bulma şansı artar.
sorulacak = user_movie_df.notna().sum().sort_values(ascending=False).head(10).index.tolist()


# ---- Yeni kısım 2: H11 kullanıcı tabanlı defterindeki user_based_recommender, yeni kullanıcı için ----
# Defterdeki fonksiyondan üç farkı var:
#   1. Kullanıcı puan tablosunda yok. Önce onun puanlarını yeni bir satır olarak tabloya ekliyoruz (numarası 0).
#   2. "İzlediği filmler" ratings.csv dosyasından değil, kendi verdiği puanlardan geliyor.
#   3. Ekrana yazdırmak (print) yerine ara sonuçları da döndürüyoruz: kaç aday, kaç komşu, komşular kimler.
#      Komşular tablosunda her komşunun kaç ortak filme dayandığı (ortak_film) da yer alır.
def user_based_recommender_yeni(puanlar, user_movie_df, threshold=0.45, ratio=0.60, min_komsu=3, n=10):
    user_id = 0
    # 1. Yeni kullanıcının satırı tabloya eklenir
    yeni_satir = pd.DataFrame(puanlar, index=pd.Index([user_id], name="userId"))
    tablo = pd.concat([user_movie_df, yeni_satir.reindex(columns=user_movie_df.columns)])
    # Adım 2: kullanıcının izlediği filmler
    random_user_df = tablo[tablo.index == user_id]
    movies_watched = random_user_df.columns[random_user_df.notna().any()].tolist()
    # Adım 3: ortak film izleyenler (kullanıcının kendisi hariç)
    movies_watched_df = tablo[movies_watched]
    user_movie_count = movies_watched_df.T.notnull().sum()
    users_same_movies = user_movie_count[(user_movie_count > len(movies_watched) * ratio) &
                                         (user_movie_count.index != user_id)].index
    # Adım 4: korelasyon ve komşular
    final_df = pd.concat([movies_watched_df[movies_watched_df.index.isin(users_same_movies)],
                          random_user_df[movies_watched]])
    corr = final_df.T.corr()[user_id].drop(user_id)
    top_users = corr[corr >= threshold].reset_index()
    top_users.columns = ["userId", "corr"]
    komsular = top_users.copy()
    komsular["userId"] = komsular["userId"].astype(int)
    komsular["ortak_film"] = movies_watched_df.loc[komsular["userId"]].notna().sum(axis=1).values   # korelasyon kaç filme dayanıyor?
    bilgi = {"film": len(movies_watched), "aday": len(users_same_movies), "komsu": len(top_users),
             "hesaplanamayan": int(corr.isna().sum()),
             "komsular": komsular.sort_values(["corr", "ortak_film"], ascending=False)}
    if top_users.empty:
        return pd.DataFrame(), bilgi
    # Adım 5: ağırlıklı ortalama, izlenenleri ve az komşulu filmleri çıkar
    top_users_ratings = top_users.merge(rating[["userId", "movieId", "rating"]], how="inner")
    top_users_ratings["weighted_rating"] = top_users_ratings["corr"] * top_users_ratings["rating"]
    rec = top_users_ratings.groupby("movieId").agg(toplam=("weighted_rating", "sum"),
                                                   benzerlik_toplami=("corr", "sum"),
                                                   komsu_sayisi=("userId", "count")).reset_index()
    rec["weighted_rating"] = rec["toplam"] / rec["benzerlik_toplami"]
    izledigi = movie.loc[movie["title"].isin(movies_watched), "movieId"]   # 2. kendi puanlarından
    rec = rec[~rec["movieId"].isin(izledigi) & (rec["komsu_sayisi"] >= min_komsu)]
    rec = rec.sort_values("weighted_rating", ascending=False).head(n)
    return rec.merge(movie[["movieId", "title"]])[["title", "weighted_rating", "komsu_sayisi"]], bilgi


# ---- Yeni kısım 3: arayüz ----
# st.expander açılıp kapanan bir kutu. Eşikleri burada değiştirilebilir yapıyoruz.
with st.expander("Ayarlar (eşikler)"):
    threshold = st.slider("Korelasyon eşiği (threshold)", 0.0, 1.0, 0.45, 0.05)
    ratio = st.slider("Ortak film oranı (ratio)", 0.1, 1.0, 0.60, 0.05)
    min_komsu = st.slider("Bir filmi en az kaç komşu puanlamış olmalı (min_komsu)", 1, 10, 3)

# st.form içindeki öğeler değiştiğinde sayfa yeniden çalışmaz; yalnız düğmeye basınca çalışır.
# 10 puanı tek tek değiştirirken her seferinde hesap yapılmasını istemiyoruz.
SECENEKLER = ["izlemedim", 1, 2, 3, 4, 5]
with st.form("puanlar"):
    st.write("Aşağıdaki filmleri puanlayın. İzlemediklerinizi 'izlemedim' bırakın.")
    sol, sag = st.columns(2)
    secimler = {}
    for i, film in enumerate(sorulacak):
        kutu = sol if i % 2 == 0 else sag
        secimler[film] = kutu.select_slider(film, SECENEKLER, value="izlemedim", key=film)
    gonder = st.form_submit_button("Öneri getir")

if gonder:
    puanlar = {film: [float(p)] for film, p in secimler.items() if p != "izlemedim"}
    if not puanlar:
        st.warning("Hiç puan vermediniz. En az birkaç film puanlayın.")
        st.stop()

    oneriler, bilgi = user_based_recommender_yeni(puanlar, user_movie_df, threshold, ratio, min_komsu)

    # Ara sonuçlar: defterdeki adımların sayıları
    k1, k2, k3 = st.columns(3)
    k1.metric("Puanladığın film", bilgi["film"])
    k2.metric("Aday kullanıcı", bilgi["aday"], help=f"Bu filmlerin %{ratio * 100:.0f}'ından fazlasını izlemiş kullanıcılar")
    k3.metric("Komşu", bilgi["komsu"], help=f"Korelasyonu {threshold} ve üzeri olan adaylar")

    if bilgi["komsu"] == 0:
        if len({p[0] for p in puanlar.values()}) == 1:
            st.error("Bütün filmlere aynı puanı verdiniz. Puanlarınızın ortalamadan sapması sıfır olduğu için "
                     "korelasyon hesaplanamadı, hiç komşu bulunamadı.")
        elif bilgi["aday"] == 0:
            st.error("Puanladığınız filmlerin yeterli kısmını izlemiş kullanıcı yok. Daha fazla film puanlayın ya da oranı düşürün.")
        else:
            st.error("Adaylar var ama hiçbiri eşiği geçemedi. Korelasyon eşiğini düşürmeyi deneyin.")
    elif oneriler.empty:
        st.warning(f"Komşular var ama en az {min_komsu} komşunun puanladığı film yok. min_komsu değerini düşürün.")
    else:
        st.subheader("Sana önerdiklerimiz")
        st.dataframe(oneriler, hide_index=True, width="stretch")

    with st.expander("Komşuların kimler? (en benzer kullanıcılar)"):
        st.caption("ortak_film: korelasyonun dayandığı ortak film sayısı. Korelasyonu 1 olan ama az ortak filme dayanan "
                   "komşulara dikkat edin. İki nokta her zaman bir doğru üzerindedir.")
        st.dataframe(bilgi["komsular"], hide_index=True)
