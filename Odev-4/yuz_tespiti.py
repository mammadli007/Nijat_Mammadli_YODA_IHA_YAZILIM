
import cv2
import time
from collections import deque

# Yüzleri bulmak için OpenCV'nin hazır modelini kullanıyoruz
yuz_modeli = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

# Model düzgün yüklenmiş mi diye kontrol ediyoruz
if yuz_modeli.empty():
    print("Yuz tanima modeli yuklenemedi!")
    exit()

# Kamerayı açıyoruz
kamera = cv2.VideoCapture(0)

if not kamera.isOpened():
    print("Kamera acilamadi!")
    exit()

# Kamera görüntüsünü biraz daha düzgün bir boyuta ayarlıyoruz
kamera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
kamera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

# Yüzün son 60 merkez noktasını burada tutacağız
merkez_noktalari = deque(maxlen=60)

# Yüzün ilk görüldüğü zamanı saklayacağız
baslangic_zamani = None

while True:

    # Kameradan görüntüyü alıyoruz
    ret, frame = kamera.read()

    if not ret:
        print("Goruntu alinamadi!")
        break

    # Görüntüyü ayna gibi çeviriyoruz
    frame = cv2.flip(frame, 1)

    # Yüzleri bulmak için görüntünün gri hâli gerekiyor
    gri = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Görüntüdeki yüzleri tespit ediyoruz
    yuzler = yuz_modeli.detectMultiScale(
        gri,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(50, 50)
    )

    # Başlangıçta ekranda gösterilecek süreyi sıfır kabul ediyoruz
    gecen_sure = 0

    if len(yuzler) > 0:

        # Birden fazla yüz varsa en büyük olanı takip ediyoruz
        x, y, w, h = max(yuzler, key=lambda yuz: yuz[2] * yuz[3])

        # Yüzün tam orta noktasını hesaplıyoruz
        merkez_x = x + w // 2
        merkez_y = y + h // 2

        # İlk kez yüz bulduğumuzda başlangıç zamanını kaydediyoruz
        if baslangic_zamani is None:
            baslangic_zamani = time.time()

        # Yüzün kaç saniyedir kamerada olduğunu hesaplıyoruz
        gecen_sure = time.time() - baslangic_zamani

        # Yüzün çevresine yeşil bir çerçeve çiziyoruz
        cv2.rectangle(
            frame,
            (x, y),
            (x + w, y + h),
            (0, 220, 0),
            3
        )

        # Çerçevenin üstüne küçük bir bilgi yazıyoruz
        cv2.putText(
            frame,
            "YUZ ALGILANDI",
            (x, y - 12),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 220, 0),
            2,
            cv2.LINE_AA
        )

        # Yüzün merkezine kırmızı bir nokta koyuyoruz
        cv2.circle(
            frame,
            (merkez_x, merkez_y),
            7,
            (0, 0, 255),
            -1
        )

        # Merkez noktasını hareket listesine ekliyoruz
        merkez_noktalari.append((merkez_x, merkez_y))

        # Son hareket noktalarını birbirine bağlıyoruz
        for i in range(1, len(merkez_noktalari)):

            cv2.line(
                frame,
                merkez_noktalari[i - 1],
                merkez_noktalari[i],
                (255, 150, 0),
                2,
                cv2.LINE_AA
            )

        # Koordinatları ekranın sol üstünde göstereceğiz
        koordinat_yazisi = f"Merkez: X={merkez_x}  Y={merkez_y}"

    else:

        # Yüz kameradan çıkınca sayaç ve hareket izi sıfırlanıyor
        baslangic_zamani = None
        merkez_noktalari.clear()

        koordinat_yazisi = "Yuz bekleniyor..."

    # Bilgilerin arkasına koyu renkli bir alan ekliyoruz
    bilgi_alani = frame.copy()

    cv2.rectangle(
        bilgi_alani,
        (10, 10),
        (430, 85),
        (25, 25, 25),
        -1
    )

    cv2.rectangle(
        bilgi_alani,
        (frame.shape[1] - 280, 10),
        (frame.shape[1] - 10, 85),
        (25, 25, 25),
        -1
    )

    # Bilgi alanlarını görüntüyle hafifçe karıştırıyoruz
    frame = cv2.addWeighted(bilgi_alani, 0.65, frame, 0.35, 0)

    # Koordinat bilgisini sol üstte gösteriyoruz
    cv2.putText(
        frame,
        koordinat_yazisi,
        (25, 55),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2,
        cv2.LINE_AA
    )

    # Geçen süreyi sağ üstte gösteriyoruz
    sure_yazisi = f"Sure: {gecen_sure:.2f} saniye"

    cv2.putText(
        frame,
        sure_yazisi,
        (frame.shape[1] - 265, 55),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (0, 220, 255),
        2,
        cv2.LINE_AA
    )

    # Pencerenin altına kullanım bilgisini ekliyoruz
    cv2.putText(
        frame,
        "Cikmak icin Q tusuna basin",
        (20, frame.shape[0] - 20),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (255, 255, 255),
        1,
        cv2.LINE_AA
    )

    # Son görüntüyü ekranda açıyoruz
    cv2.imshow("OpenCV - Yuz Tespiti ve Takibi", frame)

    # Q tuşuna basılırsa döngüden çıkıyoruz
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

# Program bitince kamerayı ve görüntü pencerelerini kapatıyoruz
kamera.release()
cv2.destroyAllWindows()
