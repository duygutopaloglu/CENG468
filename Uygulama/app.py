# CENG468 · Film öneri uygulaması (birleşik)
#
# Basamak 2 (ürün tabanlı) ve Basamak 3 (yeni kullanıcı, kullanıcı tabanlı) tek uygulamada, iki sekmede.
#
# Yerelde çalıştırma (CENG468 klasöründe):
#     uv run streamlit run Uygulama/app.py
#
# uv kullanmıyorsanız (Anaconda ya da başka bir Python ortamı), önce bir kez kurulum yapın,
# sonra python -m ile çalıştırın:
#     pip install streamlit pandas
#     python -m streamlit run Uygulama/app.py
#
# Community Cloud'da: repo, dal (main) ve dosya yolu olarak Uygulama/app.py seçilir.

from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(page_title="CENG468 Film Öneri", page_icon="🎬", layout="wide")
st.title("CENG468 · Film öneri uygulaması")
st.caption("MovieLens ml-latest-small verisiyle iki işbirlikçi filtreleme yöntemi")

# ---- Veri ve puan tablosu (Basamak 1) ----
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


# ---- Öneri fonksiyonları (Basamak 2 ve 3) ----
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


def user_based_recommender_yeni(puanlar, user_movie_df, threshold=0.45, ratio=0.60, min_komsu=3, n=10):
    user_id = 0
    yeni_satir = pd.DataFrame(puanlar, index=pd.Index([user_id], name="userId"))
    tablo = pd.concat([user_movie_df, yeni_satir.reindex(columns=user_movie_df.columns)])
    random_user_df = tablo[tablo.index == user_id]
    movies_watched = random_user_df.columns[random_user_df.notna().any()].tolist()
    movies_watched_df = tablo[movies_watched]
    user_movie_count = movies_watched_df.T.notnull().sum()
    users_same_movies = user_movie_count[(user_movie_count > len(movies_watched) * ratio) &
                                         (user_movie_count.index != user_id)].index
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
    top_users_ratings = top_users.merge(rating[["userId", "movieId", "rating"]], how="inner")
    top_users_ratings["weighted_rating"] = top_users_ratings["corr"] * top_users_ratings["rating"]
    rec = top_users_ratings.groupby("movieId").agg(toplam=("weighted_rating", "sum"),
                                                   benzerlik_toplami=("corr", "sum"),
                                                   komsu_sayisi=("userId", "count")).reset_index()
    rec["weighted_rating"] = rec["toplam"] / rec["benzerlik_toplami"]
    izledigi = movie.loc[movie["title"].isin(movies_watched), "movieId"]
    rec = rec[~rec["movieId"].isin(izledigi) & (rec["komsu_sayisi"] >= min_komsu)]
    rec = rec.sort_values("weighted_rating", ascending=False).head(n)
    return rec.merge(movie[["movieId", "title"]])[["title", "weighted_rating", "komsu_sayisi"]], bilgi


# ---- İki sekme ----
sekme1, sekme2 = st.tabs(["Film seç (ürün tabanlı)", "Sen puanla (kullanıcı tabanlı)"])

with sekme1:
    st.write("Bir film seçin. Bu filme benzer puanlar almış filmleri listeleyelim.")
    filmler = sorted(user_movie_df.columns)
    secilen = st.selectbox("Film", filmler, index=filmler.index("Matrix, The (1999)"))
    sol, orta, sag = st.columns(3)
    min_ortak = sol.slider("En az ortak puanlayan (min_ortak)", 1, 100, 20)
    min_kor = orta.slider("En düşük korelasyon (min_kor)", -1.0, 1.0, 0.45, 0.05)
    n = sag.slider("Kaç öneri?", 3, 20, 10)
    sonuc = item_based_recommender_v3(secilen, user_movie_df, min_ortak=min_ortak, min_kor=min_kor, n=n)
    if sonuc.empty:
        st.warning("Bu koşullarla yeterince benzer film yok. min_ortak ya da min_kor değerini düşürmeyi deneyin.")
    else:
        if len(sonuc) < n:
            st.info(f"Koşulları geçen yalnız {len(sonuc)} film var.")
        st.dataframe(sonuc, width="stretch")
        st.bar_chart(sonuc["korelasyon"], horizontal=True)

with sekme2:
    sorulacak = user_movie_df.notna().sum().sort_values(ascending=False).head(10).index.tolist()
    with st.expander("Ayarlar (eşikler)"):
        threshold = st.slider("Korelasyon eşiği (threshold)", 0.0, 1.0, 0.45, 0.05)
        ratio = st.slider("Ortak film oranı (ratio)", 0.1, 1.0, 0.60, 0.05)
        min_komsu = st.slider("Bir filmi en az kaç komşu puanlamış olmalı (min_komsu)", 1, 10, 3)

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
        else:
            oneriler, bilgi = user_based_recommender_yeni(puanlar, user_movie_df, threshold, ratio, min_komsu)
            k1, k2, k3 = st.columns(3)
            k1.metric("Puanladığın film", bilgi["film"])
            k2.metric("Aday kullanıcı", bilgi["aday"])
            k3.metric("Komşu", bilgi["komsu"])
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
                           "komşulara dikkat edin.")
                st.dataframe(bilgi["komsular"], hide_index=True)
