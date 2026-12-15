# Uygulama: Streamlit ile film öneri uygulaması

Bu klasör, derste işlenen işbirlikçi filtreleme yöntemlerini tarayıcıda çalışan bir uygulamaya dönüştürür. Uygulama basamak basamak kurulur. Her dosya bir öncekinin üzerine tek bir yenilik ekler ve tek başına çalışır.

| Dosya | Yenilik |
|---|---|
| `adim0_merhaba.py` | Streamlit'in çalışma mantığı. Her etkileşimde dosya baştan sona yeniden çalışır. |
| `adim1_veri.py` | Verinin yüklenmesi ve önbellek (`@st.cache_data`) |
| `adim2_urun_tabanli.py` | Seçilen filme benzeyen filmler (ürün tabanlı işbirlikçi filtreleme) |
| `adim2b_korelasyon_esigi.py` | Aynı öneri, korelasyon için bir alt sınırla (`min_kor`). Basamak 2 ile yan yana çalıştırılıp karşılaştırılır |
| `adim3_yeni_kullanici.py` | Yeni bir kullanıcı 10 filme puan verir, sistem ona öneri yapar (kullanıcı tabanlı işbirlikçi filtreleme) |
| `app.py` | İki yöntemin iki sekmede birleştirilmiş hâli |

## Çalıştırma

İlk kez çalıştırmadan önce CENG468 klasöründe ortamı güncelleyin:

```
git pull
uv sync
```

Ardından CENG468 klasöründeyken istediğiniz basamağı çalıştırın:

```
uv run streamlit run Uygulama/adim0_merhaba.py
```

### uv kullanmıyorsanız

Defterleri çalıştırdığınız Python ortamında (örneğin Anaconda) önce bir kez Streamlit'i kurun, sonra dosyayı `python -m` ile çalıştırın:

```
pip install streamlit pandas
python -m streamlit run Uygulama/adim0_merhaba.py
```

Kod Python 3.11 ve pandas 2 ile de çalışır. Google Colab bu uygulamayı açamaz, yerel bir Python ortamı gerekir.

### Uyarı

Dosyayı VS Code'daki ▶ (Run Python File) düğmesiyle çalıştırmayın. Bu düğme sayfayı açmaz ve terminali "missing ScriptRunContext" uyarılarıyla doldurur. Streamlit dosyaları her zaman terminalde `streamlit run` komutuyla çalıştırılır.

Tarayıcıda `http://localhost:8501` adresi açılır. Uygulamayı durdurmak için terminalde `Ctrl+C` tuşlarına basın.

## Veri

`veri/` klasöründeki dosyalar MovieLens ml-latest-small veri setidir (GroupLens Research, University of Minnesota). Kullanım koşulları `veri/README.txt` dosyasındadır. Veri setinin aynı koşullarla ve ticari olmayan amaçla yeniden dağıtılmasına izin verilmektedir.

## İnternette yayınlama (Streamlit Community Cloud)

1. share.streamlit.io adresinde GitHub hesabınızla oturum açın.
2. "Create app" seçeneğinde repoyu, dalı (`main`) ve dosya yolunu (`Uygulama/app.py`) seçin.
3. Bağımlılıklar bu klasördeki `requirements.txt` dosyasından kurulur.
