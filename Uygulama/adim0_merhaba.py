# CENG468 · Streamlit Basamak 0: Merhaba
#
# Streamlit ile yazılan uygulama sıradan bir Python dosyasıdır.
# Terminalde CENG468 klasöründeyken şu komutla çalıştırılır:
#
#     uv run streamlit run Uygulama/adim0_merhaba.py
#
# uv kullanmıyorsanız (Anaconda ya da başka bir Python ortamı), önce bir kez kurulum yapın,
# sonra python -m ile çalıştırın:
#     pip install streamlit pandas
#     python -m streamlit run Uygulama/adim0_merhaba.py
#
# Komut tarayıcıda bir sayfa açar (http://localhost:8501).
# Dosyayı değiştirip kaydedince sayfanın sağ üstünde "Rerun" çıkar; tıklayınca sayfa yenilenir.
# Terminalde Ctrl+C uygulamayı durdurur.

from datetime import datetime

import streamlit as st

# Sayfadaki her öğe tek satır kodla gelir. st.title bir başlık yazar.
st.title("CENG468 · Film öneri uygulaması")

# st.write metin, sayı, tablo gibi hemen her şeyi ekrana yazar.
st.write("Bu sayfanın tamamı tek bir Python dosyasından oluşuyor.")

# st.slider bir kaydırıcı ekler. Kullanıcının seçtiği değer doğrudan bir değişkene gelir.
n = st.slider("Kaç öneri istiyorsun?", min_value=1, max_value=20, value=5)

st.write(f"Seçtiğin sayı: {n}")

# Streamlit'in en önemli kuralı: kullanıcı bir şeye her dokunduğunda dosya BAŞTAN SONA yeniden çalışır.
# Aşağıdaki saat bunu gösterir. Kaydırıcıyı oynatın: saat her seferinde değişir.
st.caption(f"Dosya en son şu saniyede çalıştı: {datetime.now():%H:%M:%S}")
