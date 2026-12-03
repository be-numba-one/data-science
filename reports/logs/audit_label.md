   # Audit Ketepatan Label

Sampel acak 20 pesan per intent (seed 20261203), total 160 baris, diambil dari
`data/processed/dataset_clean.csv`. Pemeriksaan memakai daftar kata kunci per intent.

## 1. Ringkasan

| Ukuran | Nilai |
|---|---|
| Sampel diperiksa | 160 |
| Punya kata kunci pendukung | 132 (82.5%) |
| Tanpa kata kunci pendukung | 28 (17.5%) |

| Intent | Sesuai | Tanpa kata kunci pendukung |
|---|---|---|
| `harga` | 16 | 4 |
| `jam_operasional` | 18 | 2 |
| `komplain` | 16 | 4 |
| `layanan` | 17 | 3 |
| `lokasi` | 10 | 10 |
| `pemesanan` | 19 | 1 |
| `sapaan_umum` | 17 | 3 |
| `status_pesanan` | 19 | 1 |

## 2. Sampel

Kolom keputusan diisi manual: `benar`, `salah`, atau `ragu`.

### harga

| No | ID | Teks | Kata kunci | Status | Keputusan |
|---|---|---|---|---|---|
| 1 | `msg_000778` | min jas berapa, dgn kemeja berapa | berapa | sesuai |  |
| 2 | `msg_001560` | sore min tarif sama dai beda berapa ya kak | tarif, berapa | sesuai |  |
| 3 | `msg_001681` | siang kak ya jas berapa, sama kemeja berapa ya | berapa | sesuai |  |
| 4 | `msg_002354` | mba harga cuci tas sama sprei beda ga dong mink | harga | sesuai |  |
| 5 | `msg_002432` | siang kak kalau bayar dana ada admin fee ga min , | - | perlu ditinjau |  |
| 6 | `msg_002883` | ada harga khusus mahasiswa gak min | harga | sesuai |  |
| 7 | `msg_003280` | halo mink minta list harga lengkap dong | harga | sesuai |  |
| 8 | `msg_005291` | malem kakak brapa minimal order biar gratis anter jemput kak | - | perlu ditinjau |  |
| 9 | `msg_005310` | bang kalau antar jemput ada biaya tambahan gak dong | biaya | sesuai |  |
| 10 | `msg_006170` | hallo kak tarif laundry kiloan di sini berapa sih | tarif, berapa | sesuai |  |
| 11 | `msg_006210` | min bedcover king size berapa ya biayanya nih ya | berapa, biaya | sesuai |  |
| 12 | `msg_006221` | pagi min kalao antar jemput ada biaya tambahan gak | biaya | sesuai |  |
| 13 | `msg_007634` | halo min ada biaya tambahan buat noda membandel gak kak | biaya | sesuai |  |
| 14 | `msg_008982` | kalau bayar transfer bca ada admin fee gak ya | - | perlu ditinjau |  |
| 15 | `msg_009121` | dress itungannya per kg atau satuan, harganya brapa kak | harga, per kg | sesuai |  |
| 16 | `msg_009572` | harga setrika saja per kg brp ya dong admin | harga, brp, per kg | sesuai |  |
| 17 | `msg_012639` | permisi mink minta list harga lenkap dong min? | harga | sesuai |  |
| 18 | `msg_012941` | mas berarti cuci setrika 3 hari 6rb ya, bukan yang lain?? | - | perlu ditinjau |  |
| 19 | `msg_013391` | halo min hargaa cuci bedcover sama selimut satu paket berapa ya kak ya | harga, berapa | sesuai |  |
| 20 | `msg_015906` | bang ada biaya tambahan buat noda membandel nggak dong ya | biaya | sesuai |  |

### jam_operasional

| No | ID | Teks | Kata kunci | Status | Keputusan |
|---|---|---|---|---|---|
| 1 | `msg_000056` | halo kakk hari jumat buka gak nih. | buka | sesuai |  |
| 2 | `msg_000549` | assalamualaikum mink tanggal merah buka atau tutup dong min | buka, tutup, tanggal merah | sesuai |  |
| 3 | `msg_000608` | mas tutupnya jam 9 malem atau lebih cepat ya kak | jam, tutup, tutupnya | sesuai |  |
| 4 | `msg_002316` | min hari sabtu buka gak min | buka | sesuai |  |
| 5 | `msg_003105` | sore ini masih bisa order gak | - | perlu ditinjau |  |
| 6 | `msg_005012` | kak same day kalau order jam 2 sian masih bisa kak | jam | sesuai |  |
| 7 | `msg_005627` | kak operasional dari senin sampai sabtu ya dong min | operasional | sesuai |  |
| 8 | `msg_006175` | mas jam setrika tutup jam berapa ya kak | jam, tutup | sesuai |  |
| 9 | `msg_006219` | jemput cucian aku sampai jam brapa ya | jam, sampai jam | sesuai |  |
| 10 | `msg_008563` | mba min besok tanggal merah buka gak nih dong min | buka, tanggal merah | sesuai |  |
| 11 | `msg_008571` | mba hari kamis buka gak kak | buka | sesuai |  |
| 12 | `msg_009894` | bang batas order same day jam berapa ya | jam, batas order | sesuai |  |
| 13 | `msg_009901` | hallo kakk sekarang masih buka gak dong | buka, masih buka | sesuai |  |
| 14 | `msg_010118` | tutupnia jam 9 malem atau lebih cepat ya min | jam, tutup | sesuai |  |
| 15 | `msg_010534` | pagi min hari minggu tetap buka ! | buka, minggu | sesuai |  |
| 16 | `msg_012195` | assalamualaikum min tutup jam brp ya biasanya dong min | jam, tutup | sesuai |  |
| 17 | `msg_012498` | permisi kek min malem terakhir ambil pakaian jam brp | jam | sesuai |  |
| 18 | `msg_013625` | halo ka sore ini masih bisa order gak! | - | perlu ditinjau |  |
| 19 | `msg_014188` | kak hari minggu tutup ya. | tutup, minggu | sesuai |  |
| 20 | `msg_014283` | permisi ka tanggal merah buka atau tutup ya kak , | buka, tutup, tanggal merah | sesuai |  |

### komplain

| No | ID | Teks | Kata kunci | Status | Keputusan |
|---|---|---|---|---|---|
| 1 | `msg_000775` | permisi kak ya udah bayar tapi cucian belum dijemput dong mink | belum dijemput | sesuai |  |
| 2 | `msg_001393` | siang kak noda saus di kebaya masih kelihatan | noda | sesuai |  |
| 3 | `msg_001478` | assalamualaikum min gue minta tanpa parfum tapi malah dikasih ya kak | parfum, dikasih | sesuai |  |
| 4 | `msg_001783` | permisi kak adminnya slow respon banget, odah chat dari jam 11 kak?! | respon | sesuai |  |
| 5 | `msg_002033` | permisi mimin baju-baju saya luntur setelah laundry di sini | luntur | sesuai |  |
| 6 | `msg_002306` | cucianku saya masih ada noda, padahal udah dicuci ya min | noda | sesuai |  |
| 7 | `msg_002960` | min admin janji hubungi lagi tapi nggak ka ~ | janji | sesuai |  |
| 8 | `msg_003463` | bang saya minta tanpa parfum tapi malah dikasih ya kak | parfum, dikasih | sesuai |  |
| 9 | `msg_005447` | assalamualaikum min kurir jemputnya lama sekali, nunggu 2 jam kakk | lama sekali | sesuai |  |
| 10 | `msg_005944` | nota cin26100703418 pesanan saya belum diproses dari kemarin dong min | - | perlu ditinjau |  |
| 11 | `msg_006117` | halo mink admin janji hubungi lagi tapi tdk ya | janji | sesuai |  |
| 12 | `msg_006236` | adminnya slow respon banget, udah chat dari jam 4 sore min?. | respon | sesuai |  |
| 13 | `msg_006820` | kakak gorden saya hilang satu kak | hilang | sesuai |  |
| 14 | `msg_006992` | janji selesai sabtu tapi belom dianter min?! | janji | sesuai |  |
| 15 | `msg_009200` | mba cucian saya dikembalikan masih basah ka | - | perlu ditinjau |  |
| 16 | `msg_009597` | hallo kakak sepatu saya masih kotor setelah cuci dong.. | - | perlu ditinjau |  |
| 17 | `msg_010445` | halo mink mau komplain serius, gorden aku jadi pudar min?? | komplain | sesuai |  |
| 18 | `msg_014333` | malem kak ada rok bukan punya saya, kayaknya ketuker min? | ketuker | sesuai |  |
| 19 | `msg_014342` | kek setrikaannya ada bekas gosong kak? | - | perlu ditinjau |  |
| 20 | `msg_014822` | halo kak mau komplain, kebaya putih gue jadi belang | komplain, belang | sesuai |  |

### layanan

| No | ID | Teks | Kata kunci | Status | Keputusan |
|---|---|---|---|---|---|
| 1 | `msg_000082` | mas bisa cuci celana sekalian hilangin jamur nggak nih | bisa, cuci | sesuai |  |
| 2 | `msg_000445` | bang detergennya aman buat pakaian bayi ga ya | - | perlu ditinjau |  |
| 3 | `msg_001562` | mba kalau cuci kering aja tanpa dicuci bisa kakk | bisa, cuci | sesuai |  |
| 4 | `msg_002152` | selamat pagi kak melayani cuci sarung tebal gak ya min?.. | cuci | sesuai |  |
| 5 | `msg_002680` | hallo kak bisa request parfum lavender gak kak | bisa | sesuai |  |
| 6 | `msg_003182` | kak klo cucian dicampur boleh minta dipisah ga min? | cuci | sesuai |  |
| 7 | `msg_004433` | pagi min melayani cuci boneka tebal gak ya dong min ya | cuci | sesuai |  |
| 8 | `msg_004493` | bisa cuci kemeja sekalian hilangin jamur gak dong ! | bisa, cuci | sesuai |  |
| 9 | `msg_006328` | permisi min bisa kiloan aja tanpa coci selimut min? | bisa, kiloan, selimut | sesuai |  |
| 10 | `msg_008578` | sore min bisa dilipat rapi buat dimasukin koper | bisa | sesuai |  |
| 11 | `msg_008688` | bsa dilipat rapi buat dimasukin koper kak | - | perlu ditinjau |  |
| 12 | `msg_009038` | bisa ambil cucian yang cuma setrika saja nih ya | bisa, cuci, setrika | sesuai |  |
| 13 | `msg_009219` | sore min cuci sepatu butuh berapa lama ya | cuci, sepatu, berapa lama | sesuai |  |
| 14 | `msg_011217` | permisi min detergennya aman buat pakaian bayi gak min ya | - | perlu ditinjau |  |
| 15 | `msg_011389` | siang kak kalau cucian dicampur boleh minta dipisah gak ia kak ~ | cuci | sesuai |  |
| 16 | `msg_011432` | halo kak cuci rok berapa lama selesainya kak? | cuci, berapa lama | sesuai |  |
| 17 | `msg_013608` | permisi min bisa setrika saja aja tanpa cuci selimut kak | bisa, cuci, setrika, selimut | sesuai |  |
| 18 | `msg_014468` | ka layanan same day itu berapa jam ya | layanan | sesuai |  |
| 19 | `msg_014632` | kak bisa request wangi yang lembut gk ya kak | bisa | sesuai |  |
| 20 | `msg_015394` | cuci gorden brp lama selesainya dong | cuci, gorden | sesuai |  |

### lokasi

| No | ID | Teks | Kata kunci | Status | Keputusan |
|---|---|---|---|---|---|
| 1 | `msg_000359` | siang kak gratis ongkir kalau jaraknya setengah kilo ya kak? | - | perlu ditinjau |  |
| 2 | `msg_000580` | mas apakah ada layanan pickup di depok baru nih | - | perlu ditinjau |  |
| 3 | `msg_001191` | pagi min kalau dari kampus ui jauh gak kk | - | perlu ditinjau |  |
| 4 | `msg_001736` | share lokasi lewat wa bisa ya min ya. | lokasi | sesuai |  |
| 5 | `msg_002183` | ada cabang lain selain di kalibata ya | - | perlu ditinjau |  |
| 6 | `msg_002219` | min kalau kurir jemput bisa sampai margonda jam 4 sore kak | - | perlu ditinjau |  |
| 7 | `msg_003036` | mas parkirnya di mana ya nih | - | perlu ditinjau |  |
| 8 | `msg_003444` | mba arah dari stasiun pondok cina ke sana bgmn dong admin | arah | sesuai |  |
| 9 | `msg_003497` | alamat lengkap sama kode pos dong | alamat, kode pos | sesuai |  |
| 10 | `msg_003828` | mba kurirnya sampai daerah cinere gak min | daerah | sesuai |  |
| 11 | `msg_003839` | bang ada outlet di depok selain margonda min | - | perlu ditinjau |  |
| 12 | `msg_003841` | kak kurirnya sampai daerah kalibata ngga dong | daerah | sesuai |  |
| 13 | `msg_004028` | siang kak share lokasi lewat wa bsa | lokasi | sesuai |  |
| 14 | `msg_005929` | assalamualaikum mimin minta pin lokasi tepatnya dong min? | lokasi, pin lokasi | sesuai |  |
| 15 | `msg_006525` | alamt outletnya dmna dong min | - | perlu ditinjau |  |
| 16 | `msg_006689` | mas alamat outletnya dimana ya | alamat, dimana | sesuai |  |
| 17 | `msg_012113` | siang kak kalau dari kampus ui jauh gak ya kak | - | perlu ditinjau |  |
| 18 | `msg_013017` | assalamualaikum admin share lokasi lewat wa bisa | lokasi | sesuai |  |
| 19 | `msg_013817` | hallo kak min kalau aq di kukusan kena onkir ngga | - | perlu ditinjau |  |
| 20 | `msg_013846` | hallo kak minta pin lokasi tepatnya dong ya | lokasi, pin lokasi | sesuai |  |

### pemesanan

| No | ID | Teks | Kata kunci | Status | Keputusan |
|---|---|---|---|---|---|
| 1 | `msg_000538` | sore min mau pesan buat bedcover sama gorden min | pesan | sesuai |  |
| 2 | `msg_001220` | siang kak bisa anter jemput cucian ke kos daerah tanjung duren ya kak | jemput | sesuai |  |
| 3 | `msg_003217` | pagi min mau order tapi cucian diantar sendiri ke outlet bisa | order, antar | sesuai |  |
| 4 | `msg_004732` | pagi mink nota pesanan nanti dikirim ke wa ini ya kak | pesan | sesuai |  |
| 5 | `msg_004920` | hallo kakk jemputin cucian sekarang bisa, alamat kos pak rt nih | jemput | sesuai |  |
| 6 | `msg_006239` | pagi min bisa order lewat wa ini atau harus telepon min | order | sesuai |  |
| 7 | `msg_006608` | halo kakk mau pesen setrika saja, dicatat ia dong mink! | pesen | sesuai |  |
| 8 | `msg_006893` | admin kirim kurir jam 4 sore ke margonda ya, cucian 10 kg ya | kurir | sesuai |  |
| 9 | `msg_007045` | halo min jempot ke depok baru jam nanti ya, 5 kg min? | - | perlu ditinjau |  |
| 10 | `msg_008003` | halo mink pickup bisa rabu jam 3 sore ga | pickup | sesuai |  |
| 11 | `msg_008887` | selamat pagi kak mau booking setrika saja, dicatat ya min | booking | sesuai |  |
| 12 | `msg_010395` | halo admin mau order cuci sepatu dong, caranya bgmn ya | order | sesuai |  |
| 13 | `msg_010647` | assalamualaikum min minta tolong pickup cucian di cinere ya min | pickup | sesuai |  |
| 14 | `msg_011066` | sore min cucian 3 kg mau dijemput sabtu jam 1 siang nih | jemput | sesuai |  |
| 15 | `msg_011414` | assalamualaikum min kalau mau order harus isi data apa aja min? | order | sesuai |  |
| 16 | `msg_012094` | malem kak bisa order lewat wa ini atau harus telepon kak? | order | sesuai |  |
| 17 | `msg_014850` | siang kakak klo bayar di tempat bisa gak buat order dong mink | order, bayar | sesuai |  |
| 18 | `msg_014928` | selamat pagi kak cucian 12 kg mau dijemput besok jam 11 ya mimin | jemput | sesuai |  |
| 19 | `msg_014941` | bang pesan laundry antar jemput gimana ya min | pesan, jemput, antar | sesuai |  |
| 20 | `msg_015225` | sore min pingin request jemput buat selimut sama sprei ya min ya | jemput | sesuai |  |

### sapaan_umum

| No | ID | Teks | Kata kunci | Status | Keputusan |
|---|---|---|---|---|---|
| 1 | `msg_000377` | kak thanks ya cuciannya rapi ya kak ~ | - | perlu ditinjau |  |
| 2 | `msg_000773` | permisi kak permisi numpang tanya min | permisi | sesuai |  |
| 3 | `msg_001034` | permisi kak ya oke kak makasih banyak ya kak | permisi, makasih | sesuai |  |
| 4 | `msg_001076` | siang kak ya permisi numpang tanya ya min | siang, permisi | sesuai |  |
| 5 | `msg_001270` | sip, nanti saya kabarin lagi ya kak | - | perlu ditinjau |  |
| 6 | `msg_001852` | admin thanks ya cuciannya rapi ya min | admin | sesuai |  |
| 7 | `msg_002566` | sore admin halo kak, semoga harinya lancar min | halo, sore, admin | sesuai |  |
| 8 | `msg_002949` | siang kak adminnya lagi aktif min | siang, admin | sesuai |  |
| 9 | `msg_003260` | permisi mau nanya ka? ya | permisi | sesuai |  |
| 10 | `msg_005114` | hallo ya | hallo | sesuai |  |
| 11 | `msg_006308` | kak mau konfirmasi, ini cinta laundry di srenseng sawah kan min | - | perlu ditinjau |  |
| 12 | `msg_007261` | siang kak makasih responnya cepet min? | siang, makasih | sesuai |  |
| 13 | `msg_008053` | permisi min siang kak yaak kak | siang, permisi | sesuai |  |
| 14 | `msg_009452` | halo ya min ya | halo | sesuai |  |
| 15 | `msg_010679` | sore mink mau nanya soal laundry boleh nggak ya min | sore | sesuai |  |
| 16 | `msg_011298` | selamat pagi kak malem min dong min | pagi | sesuai |  |
| 17 | `msg_011607` | selamat pagi salam kenal ya min | pagi, salam | sesuai |  |
| 18 | `msg_012254` | selamat pagi admin kakk | pagi, admin | sesuai |  |
| 19 | `msg_012630` | halo mimin adminnya lagi aktif min? ya | halo, admin | sesuai |  |
| 20 | `msg_014077` | pagi min thanks ya cuciannya rapi | pagi | sesuai |  |

### status_pesanan

| No | ID | Teks | Kata kunci | Status | Keputusan |
|---|---|---|---|---|---|
| 1 | `msg_000104` | halo kakak mau konfirmasi pesanan gue sudah diterima admin atau blm kak | sudah, udah | sesuai |  |
| 2 | `msg_000492` | halo min tolong cekin cucian saya, sabtu udah dianter | udah, cek | sesuai |  |
| 3 | `msg_000895` | selamat pagi kak status cucian rian di cinere dah bs diambil admin | status, diambil | sesuai |  |
| 4 | `msg_002103` | halo kak update cucian atas nama shinta dong | update | sesuai |  |
| 5 | `msg_002313` | status pesanan sy gimana ya, dari senin belum ada kabar kakk | status, belum | sesuai |  |
| 6 | `msg_002773` | selamat pagi kak ya baju salma yang masuk jumat udh bisa dijemput ya kak | - | perlu ditinjau |  |
| 7 | `msg_002981` | nota cin26100703418 sudah bisa diambil atau masih diproses .. | sudah, udah, nota, diambil, diproses | sesuai |  |
| 8 | `msg_003153` | sore min status cucian aku vina di tanjung duren udah bisa diambil kak? | status, udah, diambil | sesuai |  |
| 9 | `msg_003965` | progres cucian saya yang cuci sepatu udah sampai mana | udah, progres | sesuai |  |
| 10 | `msg_005715` | malem kak admin tolong cekin cucian saya, lusa udah dianter min | udah, cek | sesuai |  |
| 11 | `msg_006453` | min pesanan saya 10 kg, statusnya sekarang apa kak | status | sesuai |  |
| 12 | `msg_010965` | permisi kek mau ambil sendiri, cucianku an. lina udah siap dong | udah, siap | sesuai |  |
| 13 | `msg_011106` | bang nota cin26092803245 udah dijemput atau belum dong min | belum, udah, nota | sesuai |  |
| 14 | `msg_011496` | malem kak update cucian atas nama dian dong | update | sesuai |  |
| 15 | `msg_012819` | permisi min mau nanya cucian saya udah keluar dari mesin belum min? | belum, udah | sesuai |  |
| 16 | `msg_014073` | cucianku yang dijemput sabtu siang sdh selesai min | selesai | sesuai |  |
| 17 | `msg_014236` | pagi min progres cucian saya yang cuci selimut udah sampai mana min | udah, progres | sesuai |  |
| 18 | `msg_014272` | halo mimin pesanan nota cin26101903724 kok statusnya belum berubah kak | status, belum, nota | sesuai |  |
| 19 | `msg_014689` | mba cucian atas nama agus udah selesai belum ya | selesai, belum, udah | sesuai |  |
| 20 | `msg_014883` | halo kak udah dibayar ya pesanan hendra, tinggal nunggu selesai kak | selesai, udah | sesuai |  |

## 3. Temuan

- Kelas dengan dukungan kata kunci terendah: `lokasi` (10 dari 20).
- `lokasi` banyak berisi pertanyaan jangkauan jemput, yang bertumpang tindih dengan `pemesanan`;
  aturan anotasi perlu menegaskan bahwa pertanyaan alamat atau jangkauan masuk `lokasi`,
  sedangkan permintaan penjemputan masuk `pemesanan`.
- Kelas lain di atas 80%, artinya sampel cukup konsisten dengan aturan anotasi.

## 4. Cara Menyelesaikan

1. Baca tiap baris, isi kolom keputusan.
2. Baris `salah` dikumpulkan: hitung berapa yang perlu dipindah ke intent lain.
3. Bila tingkat kesalahan di atas 5%, ulangi anotasi pada kelas tersebut sebelum data dipakai tim AI.
4. Simpan hasil akhir di berkas yang sama dan perbarui bagian ringkasan.

Catatan: penyaringan kata kunci hanya alat bantu. Kelas-kelas berbagi kosakata (pesan harga
menyebut nama layanan, pesan komplain menyebut proses cuci), sehingga baris tanpa kata kunci
pendukung perlu dibaca manual, dan baris dengan pendukung pun belum tentu benar.
