# Uygulama: Streamlit ile film öneri uygulaması

Bu klasör, derste işlenen işbirlikçi filtreleme yöntemlerini tarayıcıda çalışan bir uygulamaya dönüştürür. Uygulama basamak basamak kurulur. Her dosya bir öncekinin üzerine tek bir yenilik ekler ve tek başına çalışır.

Adımların görsel anlatımı ve her adım için deneme görevleri `Sunumlar/CENG468_W14_Streamlit_AdimAdim.html` dosyasındadır. Dosyayı indirdikten sonra çift tıklayarak tarayıcıda açabilirsiniz.

| Dosya | Yenilik |
|---|---|
| `adim0_merhaba.py` | Streamlit'in çalışma mantığı. Her etkileşimde dosya baştan sona yeniden çalışır. |
| `adim1_veri.py` | Verinin yüklenmesi ve önbellek (`@st.cache_data`) |
| `adim2_urun_tabanli.py` | Seçilen filme benzeyen filmler (ürün tabanlı işbirlikçi filtreleme) |
| `adim2b_korelasyon_esigi.py` | Aynı öneri, korelasyon için bir alt sınırla (`min_kor`). Basamak 2 ile yan yana çalıştırılıp karşılaştırılır |
| `adim3_yeni_kullanici.py` | Yeni bir kullanıcı 10 filme puan verir, sistem ona öneri yapar (kullanıcı tabanlı işbirlikçi filtreleme) |
| `app.py` | İki yöntemin iki sekmede birleştirilmiş hali |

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

Proje uygulamanızı herkesin tarayıcıdan açabileceği bir adrese koymak için Streamlit Community Cloud kullanılır. Hizmet ücretsizdir ve uygulamayı doğrudan bir GitHub deposundan kurar. Bu klasördeki uygulamanın yayımlanmış hali: https://ceng468-oneri.streamlit.app/

Aşağıdaki adımlar kendi proje uygulamanız içindir. Uygulamanın adının `app.py` olması gerekmez.

### 1. Uygulamanın yerelde çalıştığından emin olun

Yayımlamadan önce uygulamanız bilgisayarınızda `streamlit run` komutuyla hatasız çalışmalıdır. Yerelde çalışmayan bir uygulama sunucuda da çalışmaz.

### 2. Klasörünüzü hazırlayın

Önerilen yapı:

```
ceng468-proje/
├── app.py
├── requirements.txt
├── README.md
└── veri/
    └── ... (csv dosyaları)
```

- **`requirements.txt`**: Uygulamanın `import` ettiği paketler, her satırda bir paket. Bu klasördeki `requirements.txt` bir örnektir. Python ile birlikte gelen modüller (`os`, `pathlib`, `datetime` vb.) yazılmaz. Paketin kurulum adı ile `import` adı farklı olabilir: `import sklearn` için dosyaya `scikit-learn` yazılır. Aynı klasörde tek bir bağımlılık dosyası bulundurmak en güvenlisidir.
- **Göreli veri yolu**: Veri dosyaları kodun bulunduğu klasöre göre okunmalıdır. Bu klasördeki `app.py` dosyasında olduğu gibi:

  ```python
  from pathlib import Path
  KLASOR = Path(__file__).parent
  df = pd.read_csv(KLASOR / "veri" / "ratings.csv")
  ```

  `C:\Users\...` ya da `/Users/...` ile başlayan, bilgisayarınıza özgü yollar sunucuda bulunamaz.
- **Verinin boyutu ve lisansı**: GitHub'ın web sayfasından yüklenen her dosya en çok 25 MB olabilir. Veri daha büyükse ya da kullanım koşulları yeniden dağıtıma izin vermiyorsa örneklem veya önceden hesaplanmış bir özet tablo (örneğin benzerlik tablosu) kullanın ve bunu raporda açıklayın.
- **`README.md`**: Uygulamanın ne yaptığı ve yerelde nasıl çalıştırıldığı.

### 3. GitHub'da bir depo açın ve dosyaları yükleyin

Bu adım için git komutlarını bilmeniz gerekmez.

1. github.com adresinde oturum açın. Hesabınız yoksa ücretsiz bir hesap açın.
2. Sağ üstteki **+** menüsünden **New repository** seçin. Depoya bir ad verin (örneğin `ceng468-proje`), **Public** seçin, **Add a README file** kutusunu işaretleyin ve **Create repository** düğmesine basın.
3. Deponun sayfasında **Add file → Upload files** seçin. Dosyaları ve `veri/` klasörünü sayfaya sürükleyip bırakın. Tek seferde en çok 100 dosya yüklenebilir.
4. Sayfanın altındaki **Commit changes** düğmesine basın.

Bir dosyayı değiştirdiğinizde aynı yolla yeniden yükleyin. Aynı adlı dosyanın yerine yenisi geçer. Git kullanmayı bilenler aynı işi `git add`, `git commit` ve `git push` komutlarıyla yapabilir.

### 4. Uygulamayı share.streamlit.io üzerinde oluşturun

1. share.streamlit.io adresinde **Continue with GitHub** ile oturum açın. Streamlit, GitHub depolarınızı okumak için izin ister. İzin verin.
2. **Create app** düğmesine basın ve **Deploy a public app from GitHub** seçeneğini seçin.
3. Formu doldurun:
   - **Repository**: `kullaniciadiniz/ceng468-proje`
   - **Branch**: `main`
   - **Main file path**: `app.py`. Dosya bir alt klasördeyse klasörüyle birlikte yazılır (örneğin bu repoda `Uygulama/app.py`). Büyük ve küçük harf ayrımı vardır.
   - **App URL**: uygulamanın adresi için kısa bir ad (örneğin `ceng468-proje-ogrencino`).
4. **Advanced settings** altında Python sürümü olarak bilgisayarınızda kullandığınız sürümü seçin.
5. **Deploy** düğmesine basın. Kurulum birkaç dakika sürer. Kurulum sırasında ve sonrasında sağ alttaki **Manage app** panelinde kurulum günlüğü görünür. Hata olursa önce bu günlüğe bakın.

### 5. Sık karşılaşılan sorunlar

| Ekranda ya da günlükte | Nedeni | Çözüm |
|---|---|---|
| `ModuleNotFoundError: No module named ...` | Paket `requirements.txt` dosyasında yok | Paketi dosyaya ekleyip yeniden yükleyin |
| `FileNotFoundError` | Kodda bilgisayara özgü bir yol var ya da veri dosyası depoya yüklenmemiş | Göreli yol kullanın, veri klasörünü yükleyin |
| Uygulama çok yavaş açılıyor ya da bellek hatası veriyor | Veri büyük ya da her etkileşimde aynı hesap yeniden yapılıyor | `@st.cache_data`, örneklem ya da önceden hesaplanmış tablo |
| "This app has gone to sleep due to inactivity" | 12 saat boyunca kimse açmayan uygulamalar uyku moduna alınır | "Yes, get this app back up!" düğmesine basın, uygulama birkaç dakikada açılır |

### 6. Güncelleme

GitHub'daki dosyaları değiştirdiğinizde uygulama birkaç dakika içinde kendiliğinden yeniden kurulur. Uygulamanızı notlar açıklanana kadar silmeyin.
