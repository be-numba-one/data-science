"""Pola kalimat dan kosakata untuk data intent."""

from __future__ import annotations

import argparse
import csv
import json
import random
import re
from pathlib import Path

SEED = 20261014
INTENTS = [
    "pemesanan",
    "status_pesanan",
    "harga",
    "layanan",
    "jam_operasional",
    "lokasi",
    "komplain",
    "sapaan_umum",
]

GREET = [
    "", "", "", "min ", "kak ", "mba ", "mas ", "bang ", "halo min ", "halo kak ",
    "permisi kak ", "permisi min ", "pagi min ", "siang kak ", "sore min ",
    "malem kak ", "assalamualaikum min ", "hallo kak ", "selamat pagi kak ",
]
CLOSE = ["", "", " min", " kak", " ya", " ya min", " dong", " nih", " kak?", " min?", " ya kak", " dong min"]
NAME = [
    "rina", "dewi", "siti", "andi", "reza", "fajar", "dian", "agus", "putri", "bayu",
    "nanda", "tiara", "yoga", "intan", "dimas", "sari", "rizky", "maya", "hendra", "lia",
    "arif", "nisa", "galih", "wulan", "eko", "citra", "doni", "salsa", "adit", "mira",
    "fauzi", "lina", "haris", "natalia", "bima", "shinta", "yusuf", "devi", "rian", "aini",
    "salma", "taufik", "gita", "hafiz", "rahma", "ilham", "vina", "deni", "okta", "zaki",
]
ITEM = [
    "baju", "kemeja", "kaos", "celana", "jaket", "jeans", "bedcover", "selimut", "sprei",
    "karpet", "gorden", "sepatu", "tas", "jas", "kebaya", "mukena", "handuk", "dress",
    "rok", "sarung", "seragam kerja", "baju bayi", "boneka", "celemek", "sajadah",
]
ITEM2 = ["handuk", "selimut", "sprei", "karpet", "sepatu", "boneka", "gorden"]
SVC = [
    "cuci kering", "cuci setrika", "setrika saja", "kiloan", "satuan", "express",
    "same day", "cuci sepatu", "cuci bedcover", "cuci selimut", "cuci karpet",
    "setrika uap", "cuci gorden",
]
PAY = [
    "gopay", "ovo", "dana", "shopeepay", "qris", "transfer bank", "transfer bca",
    "cash", "tunai", "bayar di tempat", "cod",
]
DAY = ["hari ini", "besok", "lusa", "senin", "selasa", "rabu", "kamis", "jumat", "sabtu", "minggu", "kemarin", "tadi pagi"]
TIME = ["pagi", "siang", "sore", "malam", "jam 8", "jam 9", "jam 10", "jam 11", "jam 12", "jam 1 siang", "jam 2 siang", "jam 3 sore", "jam 13.00", "jam 4 sore"]
KG = ["2", "3", "4", "5", "6", "7", "8", "10", "12"]
ADDR = [
    "pondok cina", "margonda", "beji", "kemiri muka", "kukusan", "depok baru",
    "srengseng sawah", "jagakarsa", "kalibata", "cinere", "pancoran mas", "tanjung duren",
    "gang musang", "perumahan griya asri", "kos pak rt",
]
NOTA = [
    "CIN26091603137", "CIN26091803162", "CIN26092203196", "CIN26092403220",
    "CIN26092803245", "CIN26100303310", "CIN26100703418", "CIN26101103502",
    "CIN26101503611", "CIN26101903724", "CIN26102303801", "CIN26102703912",
]
PRICE_Q = ["brp", "berapa", "brp ya", "berapa ya", "brp min", "berapa kak"]

SVC_REAL = ["cuci setrika", "cuci lipat", "setrika saja", "satuan", "kiloan", "same day"]
DURASI = ["3 hari", "2 hari", "1 hari", "same day"]
HARGA_KG = ["6rb", "7rb", "9rb", "12rb"]

PAKET = ["cuci setrika 3 hari 6rb", "cuci setrika 2 hari 7rb", "cuci setrika 1 hari 9rb",
         "same day 12rb", "kiloan 3 hari 6rb", "kiloan 2 hari 7rb"]
SVC_KG = ["kiloan", "cuci setrika", "cuci lipat"]
ONGKIR = ["5rb", "5 ribu", "lima ribu", "5.000"]
RADIUS = ["500 meter", "500m", "setengah kilo"]
POLKOM = ["24 jam", "sehari"]
HARI_TUTUP = ["minggu", "tanggal merah"]
MIN_KG = ["2 kg", "2kg", "dua kilo"]

TEMPLATES: dict[str, list[str]] = {
    "pemesanan": [
        "{greet}mau {order} {svc} dong, caranya gimana{close}",
        "{greet}{order} laundry antar jemput gimana ya{close}",
        "{greet}mau booking pickup buat {time} {day} bisa{close}",
        "{greet}cucian {kg} kg mau dijemput {day} {time}{close}",
        "{greet}alamat jemput di {addr}, bisa diambil {time}{close}",
        "{greet}cara pesennya lewat mana ya, wa aja atau ada form{close}",
        "{greet}kalau mau order harus isi data apa aja{close}",
        "{greet}mau {order} cuci express, masih bisa{close}",
        "{greet}pesanan atas nama {name} mau dijemput sekarang bisa{close}",
        "{greet}bayarnya bisa pakai {pay} gak{close}",
        "{greet}terima pembayaran {pay} gak ya{close}",
        "{greet}kalau mau {order} harus dp dulu atau bayar di akhir{close}",
        "{greet}minta tolong jemput cucian di {addr} ya{close}",
        "{greet}order same day buat {item} masih keburu gak{close}",
        "{greet}gw mau {order} kiloan {kg} kg, dijemput sore bisa{close}",
        "{greet}pickup {day} pagi ke {addr}, nama {name}{close}",
        "{greet}mau tanya, cara order lewat web gimana{close}",
        "{greet}bisa jemput cucian ke kos daerah {addr}{close}",
        "{greet}mau {order} {item} satuan, minimal berapa{close}",
        "{greet}nota pesanan nanti dikirim ke wa ini ya{close}",
        "{greet}mau pesen buat {day} {time}, slotnya masih ada{close}",
        "{greet}kalau order sekarang kira-kira selesai {day} gak{close}",
        "{greet}mau {order} tapi cucian diantar sendiri ke outlet bisa{close}",
        "{greet}jemput ke {addr} jam nanti ya, {kg} kg{close}",
        "{greet}mau {order} paket express {item} {kg} kg{close}",
        "{greet}kalau bayar di tempat bisa gak buat order{close}",
        "{greet}bisa order lewat wa ini atau harus telepon{close}",
        "{greet}mau {order} cuci setrika, jemputnya {day}{close}",
        "{greet}pickup bisa {day} {time} nggak{close}",
        "{greet}mau {order} buat {item} sama {item2}{close}",
        "{greet}ada minimum order gak kalau mau {order}{close}",
        "{greet}mau {order} setrika saja, dicatat ya{close}",
        "{greet}jemput cucian sekarang bisa, alamat {addr}{close}",
        "{greet}mau {order} laundry, pembayaran pakai {pay} bisa kan{close}",
        "{greet}mau {order} buat {item} yang {kg} buah{close}",
        "{greet}kirim kurir jam {time} ke {addr} ya, cucian {kg} kg{close}",
    ],
    "status_pesanan": [
        "{greet}cucian atas nama {name} udah selesai belum{close}",
        "{greet}cek status nota {nota} dong{close}",
        "{greet}progres cucian saya yang {svc} udah sampai mana{close}",
        "{greet}pesanan {name} kapan bisa diambil{close}",
        "{greet}cucian {item} saya udah siap{close}",
        "{greet}cek dong nota {nota} atas nama {name}{close}",
        "{greet}baju {name} yang masuk {day} udah bisa dijemput{close}",
        "{greet}status pesanan saya gimana ya, dari {day} belum ada kabar{close}",
        "{greet}pesanan saya {kg} kg, statusnya sekarang apa{close}",
        "{greet}mau tanya cucian yang dikirim {day} sekarang di tahap apa{close}",
        "{greet}nota {nota} udah dijemput atau belum{close}",
        "{greet}update cucian atas nama {name} dong{close}",
        "{greet}apakah pesanan saya sudah selesai dicuci dan disetrika{close}",
        "{greet}cucian {item} saya sudah masuk proses setrika belum{close}",
        "{greet}cek status order {name} di sistem{close}",
        "{greet}pesanan {item} an. {name} sudah siap ya{close}",
        "{greet}kapan cucian saya selesai, dari {day} belum dianter{close}",
        "{greet}nota {nota} status terakhirnya apa ya{close}",
        "{greet}udah 2 hari belum ada kabar, cucian saya gimana{close}",
        "{greet}mau konfirmasi pesanan saya sudah diterima admin atau belum{close}",
        "{greet}cucian an. {name} yang {svc} udah beres blm{close}",
        "{greet}min tolong cekin cucian saya, {day} udah dianter{close}",
        "{greet}status cucian {name} di {addr} udah bisa diambil{close}",
        "{greet}pesanan nota {nota} kok statusnya belum berubah{close}",
        "{greet}udah dibayar ya pesanan {name}, tinggal nunggu selesai{close}",
        "{greet}mau nanya cucian saya udah keluar dari mesin belum{close}",
        "{greet}cek progres {item} an {name}, {kg} kg{close}",
        "{greet}pesanan saya yang express udah selesai kak{close}",
        "{greet}hari ini cucian saya jadi atau besok{close}",
        "{greet}mau ambil sendiri, cucian an. {name} udah siap{close}",
        "{greet}nota {nota} sudah bisa diambil atau masih diproses{close}",
        "{greet}cucian yang dijemput {day} {time} udah selesai{close}",
        "{greet}update dong status laundry {name}, jangan diem aja{close}",
        "{greet}pesanan saya udah dicuci atau masih antre{close}",
    ],
    "harga": [
        "{greet}hrga {svc} {PRICE_Q}{close}",
        "{greet}{svc} berapa ya per kg{close}",
        "{greet}minta pricelist buat {svc} dong{close}",
        "{greet}{item} itungannya per kg atau satuan, harganya berapa{close}",
        "{greet}kalau {item} berapa ya{close}",
        "{greet}ada diskon gak untuk {item}{close}",
        "{greet}promo minggu ini apa aja{close}",
        "{greet}berapa biaya {svc} kalau {kg} kg{close}",
        "{greet}tarif {svc} sekarang berapa{close}",
        "{greet}harga cuci {item} sama {item2} beda gak{close}",
        "{greet}kalau antar jemput ada biaya tambahan gak{close}",
        "{greet}berapa total kalau {svc} {kg} kg{close}",
        "{greet}ada paket hemat atau langganan gak, harganya gimana{close}",
        "{greet}jas berapa, sama kemeja berapa{close}",
        "{greet}cuci sepatu {PRICE_Q}{close}",
        "{greet}bedcover king size berapa biayanya{close}",
        "{greet}kalau cuci karpet per meter berapa{close}",
        "{greet}ada harga khusus mahasiswa gak{close}",
        "{greet}biaya express tambah berapa dari yang biasa{close}",
        "{greet}harga setrika saja per kg berapa ya{close}",
        "{greet}berapa minimal order biar gratis jemput{close}",
        "{greet}minta list harga lengkap dong{close}",
        "{greet}berapa ongkos cuci selimut tebal{close}",
        "{greet}harga satuan {item} berapa kak{close}",
        "{greet}kalau cuci gorden sekalian pasang berapa{close}",
        "{greet}tarif sama day beda berapa{close}",
        "{greet}ada biaya tambahan buat noda membandel gak{close}",
        "{greet}diskon kalau bawa 3 {item} bisa gak{close}",
        "{greet}harga laundry kiloan di sini berapa sih{close}",
        "{greet}berapa biaya cuci {item} {kg} biji{close}",
        "{greet}pricelist terbaru ada gak, soalnya mau hitung dulu{close}",
        "{greet}beda harga {svc} sama {svc2} berapa{close}",
        "{greet}harga cuci bedcover sama selimut satu paket berapa{close}",
        "{greet}kalau bayar {pay} ada admin fee gak{close}",
        "{greet}{paket} per kg ya{close}",
        "{greet}berarti {paket} ya, bukan yang lain{close}",
        "{greet}harga {paket} masih sama ya{close}",
    ],
    "layanan": [
        "{greet}bisa cuci {item} gak{close}",
        "{greet}melayani cuci {item} tebal gak ya{close}",
        "{greet}ada layanan {svc} gak{close}",
        "{greet}kalau {svc} aja tanpa dicuci bisa{close}",
        "{greet}bisa request parfum lavender gak{close}",
        "{greet}detergennya aman buat baju bayi gak{close}",
        "{greet}cuci {item} butuh berapa lama{close}",
        "{greet}bisa tanpa pewangi gak, buat kulit sensitif{close}",
        "{greet}bisa dilipat rapi buat dimasukin koper{close}",
        "{greet}melayani cuci {item} atau tidak{close}",
        "{greet}bisa pisah cucian warna sama putih gak{close}",
        "{greet}ada layanan cuci kering saja{close}",
        "{greet}bisa cuci {item} yang ada maniknya{close}",
        "{greet}apakah bisa setrika uap buat {item}{close}",
        "{greet}cuci {item} sama {item2} satu paket bisa{close}",
        "{greet}bisa ambil cucian yang cuma setrika saja{close}",
        "{greet}layanan same day itu berapa jam{close}",
        "{greet}express selesai berapa lama{close}",
        "{greet}cuci {item} berapa lama selesainya{close}",
        "{greet}bisa titip cucian yang tipis aja gak{close}",
        "{greet}terima cuci {item} yang bahannya sutra gak{close}",
        "{greet}bisa request wangi yang lembut gak{close}",
        "{greet}ada layanan antar jemput gak{close}",
        "{greet}ada layanan cuci {item} satuan{close}",
        "{greet}kalau cucian dicampur boleh minta dipisah gak{close}",
        "{greet}bisa cuci {item} yang kena lumpur gak{close}",
        "{greet}apakah melayani cuci {item} bayi{close}",
        "{greet}garansi luntur ada gak{close}",
        "{greet}bisa cuci {item} sekalian hilangin jamur gak{close}",
        "{greet}cuci {item} pakai air hangat bisa gak{close}",
        "{greet}ada layanan khusus buat {item} putih gak{close}",
        "{greet}bisa minta cucian disetrika lipat gantung gak{close}",
        "{greet}layanan cuci {item} bisa satuan atau harus kiloan{close}",
        "{greet}terima cucian express buat {item} gak{close}",
        "{greet}ada {svc_real} gak, atau harus {svc}{close}",
        "{greet}bisa {svc_real} aja tanpa {svc}{close}",
        "{greet}{svc_kg} minimal {min_kg} ya{close}",
    ],
    "jam_operasional": [
        "{greet}buka dari jam berapa sampai jam berapa{close}",
        "{greet}tutup jam brp biasanya{close}",
        "{greet}sekarang masih buka gak{close}",
        "{greet}batas order same day jam berapa{close}",
        "{greet}kalau same day masih bisa jam {time} gak{close}",
        "{greet}hari {day} buka gak{close}",
        "{greet}tanggal merah buka atau tutup{close}",
        "{greet}min malem terakhir ambil baju jam brp{close}",
        "{greet}hari minggu tetap buka{close}",
        "{greet}jam operasional outlet {day}{close}",
        "{greet}drop off terakhir jam berapa{close}",
        "{greet}kalau saya datang jam {time} masih dilayani gak{close}",
        "{greet}batas jam pengantaran cucian jam berapa{close}",
        "{greet}buka pagi jam berapa ya{close}",
        "{greet}libur idul fitri tutup berapa hari{close}",
        "{greet}apakah buka 24 jam{close}",
        "{greet}cut off same day pukul berapa{close}",
        "{greet}sore ini masih bisa order gak{close}",
        "{greet}jemput cucian sampai jam berapa{close}",
        "{greet}outlet buka tiap hari atau ada hari libur{close}",
        "{greet}kalau lewat jam 1 siang masih diterima gak{close}",
        "{greet}jam berapa admin aktif balas chat{close}",
        "{greet}min besok tanggal merah buka gak nih{close}",
        "{greet}buka jam 7 pagi udah ada orang{close}",
        "{greet}tutupnya jam 9 malem atau lebih cepat{close}",
        "{greet}layanan express terakhir jam berapa{close}",
        "{greet}kalau hujan begini masih buka{close}",
        "{greet}jam pickup terakhir hari ini kapan{close}",
        "{greet}apakah hari {day} operasional normal{close}",
        "{greet}same day kalau order jam 2 siang masih bisa{close}",
        "{greet}jam setrika tutup jam berapa{close}",
        "{greet}buka tanggal berapa habis libur panjang{close}",
        "{greet}jam 13.00 lewat masih bisa diterima gak ya{close}",
        "{greet}operasional dari senin sampai {weekday} ya{close}",
        "{greet}hari {hari_tutup} tutup ya{close}",
        "{greet}berati buka jam 8 sampai jam 10 malem ya{close}",
        "{greet}same day order maksimal jam 13.00 ya{close}",
    ],
    "lokasi": [
        "{greet}alamat outletnya dimana{close}",
        "{greet}lokasi laundry nya sebelah mana{close}",
        "{greet}boleh minta shareloc{close}",
        "{greet}kirim titik google maps dong{close}",
        "{greet}outletnya ada di jalan apa ya{close}",
        "{greet}patokannya apa kalau mau ke sana{close}",
        "{greet}daerah {addr} masuk jangkauan kurir gak{close}",
        "{greet}jemput sampai {addr} gak{close}",
        "{greet}ada cabang lain selain di {addr}{close}",
        "{greet}kalau dari kampus ui jauh gak{close}",
        "{greet}parkirnya di mana ya{close}",
        "{greet}alamat lengkap sama kode pos{close}",
        "{greet}tokonya dekat {addr} ya{close}",
        "{greet}minta alamat buat diantar kurir{close}",
        "{greet}kurirnya sampai daerah {addr} gak{close}",
        "{greet}min kalau saya di {addr} kena ongkir gak{close}",
        "{greet}share lokasi lewat wa bisa{close}",
        "{greet}alamat outlet yang di {addr} itu ya{close}",
        "{greet}sebelah mana patokan outletnya, dekat warung gak{close}",
        "{greet}mau antar sendiri, alamatnya mana{close}",
        "{greet}apakah ada layanan jemput di {addr}{close}",
        "{greet}dari gunadarma ke outlet berapa menit{close}",
        "{greet}min alamatnya kok di maps beda{close}",
        "{greet}outletnya di lantai berapa{close}",
        "{greet}kalau kurir jemput bisa sampai {addr} jam {time}{close}",
        "{greet}minta pin lokasi tepatnya dong{close}",
        "{greet}jangkauan antar jemput sampai mana{close}",
        "{greet}ada outlet di depok selain margonda{close}",
        "{greet}lokasi persisnya di {addr} blok mana{close}",
        "{greet}arah dari stasiun pondok cina ke sana gimana{close}",
        "{greet}alamat untuk kurir pickup ya, {addr}{close}",
        "{greet}boleh tau maps outletnya{close}",
        "{greet}alamatnya jl h m tohir ya, seberang wisma agung{close}",
        "{greet}gratis ongkir kalau jaraknya {radius} ya{close}",
        "{greet}di luar {radius} kena ongkir {ongkir} ya{close}",
    ],
    "komplain": [
        "{greet}cucian saya masih ada noda, padahal udah dicuci{close}",
        "{greet}kaos hitam saya masih ada noda{close}",
        "{greet}handuk saya jadi bau apek setelah dicuci{close}",
        "{greet}hasil setrikanya masih kusut banget{close}",
        "{greet}cucian saya telat dianter, padahal ambil express{close}",
        "{greet}janji selesai {day} tapi belum dianter{close}",
        "{greet}ada {item} bukan punya saya, kayaknya ketuker{close}",
        "{greet}{item} saya hilang satu{close}",
        "{greet}baju saya luntur setelah laundry di sini{close}",
        "{greet}pesanan saya kurang, harusnya {kg} kg{close}",
        "{greet}adminnya slow respon banget, udah chat dari {time}{close}",
        "{greet}cucian saya masih wangi deterjen yang aneh{close}",
        "{greet}{item} saya jadi rusak, ada yang sobek{close}",
        "{greet}mau komplain, {item} putih saya jadi belang{close}",
        "{greet}kok cucian orang lain masuk ke kantong saya{close}",
        "{greet}saya minta tanpa parfum tapi malah dikasih{close}",
        "{greet}nota {nota} pesanan saya belum diproses dari {day}{close}",
        "{greet}kurir jemputnya lama sekali, nunggu 2 jam{close}",
        "{greet}cucian saya dikembalikan masih basah{close}",
        "{greet}setrikaannya ada bekas gosong{close}",
        "{greet}ini kenapa {item} saya jadi mengkerut{close}",
        "{greet}mau komplain, pesanan saya salah jenis layanan{close}",
        "{greet}udah bayar tapi cucian belum dijemput{close}",
        "{greet}kerah kemeja saya masih kotor{close}",
        "{greet}noda saus di {item} masih kelihatan{close}",
        "{greet}laundry saya kelebihan hitung beratnya{close}",
        "{greet}admin janji hubungi lagi tapi nggak{close}",
        "{greet}cucian saya campur sama punya orang{close}",
        "{greet}baju favorit saya hilang setelah dicuci{close}",
        "{greet}aroma parfumnya terlalu menyengat{close}",
        "{greet}pesanan saya telat 2 hari dari estimasi{close}",
        "{greet}sepatu saya masih kotor setelah cuci{close}",
        "{greet}mau komplain serius, {item} saya jadi pudar{close}",
        "{greet}kenapa cucian saya bau apek padahal baru diambil{close}",
        "{greet}komplain maksimal {polkom} setelah cucian diterima ya{close}",
        "{greet}saya baru komplain besoknya, masih bisa gak{close}",
        "{greet}kena ongkir {ongkir} padahal rumah saya deket{close}",
    ],
    "sapaan_umum": [
        "{greet}mau tanya tanya dulu boleh{close}",
        "{greet}ini bener nomor cinta laundry{close}",
        "{greet}adminnya lagi aktif{close}",
        "{greet}permisi mau nanya{close}",
        "halo{close}",
        "hai{close}",
        "hallo{close}",
        "{greet}selamat {part} salam kenal{close}",
        "{greet}makasih responnya cepet{close}",
        "{greet}terima kasih banyak ya{close}",
        "{greet}thanks ya cuciannya rapi{close}",
        "{greet}oke sip, makasih infonya{close}",
        "{greet}assalamualaikum{close}",
        "{greet}pagi{close}",
        "{greet}siang kak{close}",
        "{greet}malem min{close}",
        "{greet}mau nanya nanya soal laundry boleh gak{close}",
        "{greet}ini admin cinta laundry ya{close}",
        "{greet}boleh minta info singkat layanannya{close}",
        "{greet}misi mau nanya nih{close}",
        "{greet}halo, saya pelanggan baru mau kenalan dulu{close}",
        "{greet}adminnya ada orang{close}",
        "{greet}test chat, masuk gak{close}",
        "{greet}kak ini bisa chat langsung ya{close}",
        "{greet}mau tanya dong, tapi belum mau order{close}",
        "{greet}terima kasih ya pelayanannya memuaskan{close}",
        "{greet}oke kak makasih banyak{close}",
        "{greet}sip, nanti saya kabarin lagi{close}",
        "{greet}permisi numpang tanya{close}",
        "{greet}halo kak, semoga harinya lancar{close}",
        "{greet}selamat pagi min{close}",
        "{greet}min ini nomor wa bisnis atau pribadi{close}",
        "{greet}oke noted, thanks min{close}",
        "{greet}mau konfirmasi, ini cinta laundry di {addr} kan{close}",
        "{greet}makasih min, responnya ramah{close}",
    ],
}

ORDER = ["pesen", "order", "pesan", "booking", "request jemput", "minta antar jemput", "orderin"]

SLOTS = {
    "greet": GREET, "close": CLOSE, "name": NAME, "item": ITEM, "item2": ITEM2,
    "svc": SVC, "svc2": SVC, "pay": PAY, "day": DAY, "time": TIME, "kg": KG,
    "addr": ADDR, "nota": NOTA, "order": ORDER, "PRICE_Q": PRICE_Q,
    "part": ["pagi", "siang", "sore", "malam"],
    "weekday": ["senin", "selasa", "rabu", "kamis", "jumat", "sabtu", "minggu"],
    "svc_real": SVC_REAL, "durasi": DURASI, "HARGA_KG": HARGA_KG, "ongkir": ONGKIR,
    "paket": PAKET, "svc_kg": SVC_KG,
    "radius": RADIUS, "polkom": POLKOM, "hari_tutup": HARI_TUTUP, "min_kg": MIN_KG,
}

SWAPS = {
    "gimana": ["gmn", "gimna", "bgmn", "caranya gimana"],
    "bisa": ["bs", "bsa", "boleh", "dapet"],
    "nggak": ["gak", "ga", "gk", "ngga", "tdk"],
    "gak": ["nggak", "ga", "gk", "ngga"],
    "udah": ["sudah", "udh", "sdh", "dah"],
    "belum": ["blm", "blom", "belom"],
    "berapa": ["brp", "brpa", "brapa"],
    "pesan": ["pesen", "order", "booking"],
    "cucian": ["cucianku", "laundry saya", "cucian aku"],
    "baju": ["pakaian", "baju-baju"],
    "kak": ["ka", "kakak", "kakk"],
    "min": ["mimin", "admin", "mink"],
    "saya": ["sy", "aq", "gw", "gue", "aku"],
    "mau": ["pengen", "pingin", "mau"],
    "kalau": ["kalo", "klo", "kl"],
    "untuk": ["utk", "buat"],
    "dengan": ["dgn", "sama"],
    "banget": ["bgt", "bngt", "sekali"],
    "terima kasih": ["makasih", "trims", "thx", "tengkyu"],
    "alamat": ["alm", "alamt"],
    "jemput": ["pickup", "jemputin", "anter jemput"],
    "harga": ["hrga", "hargaa", "tarif"],
    "hari ini": ["hr ini", "today", "skrg"],
    "sekarang": ["skrg", "now", "skrng"],
    "dimana": ["dmna", "dmana", "di mana"],
    "sama": ["sma", "dgn"],
}
SWAP_KEYS = sorted(SWAPS, key=len, reverse=True)

NORMALIZE_RE = re.compile(r"[^a-z0-9 ]+")

def fill(tpl: str, rng: random.Random) -> str:
    def repl(m: re.Match) -> str:
        key = m.group(1)
        return str(rng.choice(SLOTS[key]))

    return re.sub(r"\{(\w+)\}", repl, tpl)

def paraphrase(text: str, rng: random.Random) -> str:
    for key in SWAP_KEYS:
        if key in text and rng.random() < 0.22:
            text = re.sub(rf"\b{re.escape(key)}\b", rng.choice(SWAPS[key]), text, count=1)

    if rng.random() < 0.10:
        text = text.replace(" kak", " kak ya", 1) if " kak" in text else text + " ya"
    if rng.random() < 0.06:
        text = re.sub(r"\b(berapa|brp)\b", r"\1 ya", text, count=1)
    return text

DUP_RE = re.compile(r"\b(\w+) \1\b", re.IGNORECASE)

def finalize(text: str, rng: random.Random) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    while DUP_RE.search(text):
        text = DUP_RE.sub(r"\1", text)
    text = text.replace(" ?", "?").replace(" ,", ",")
    text = re.sub(r"\?+", "?", text)
    roll = rng.random()
    if roll < 0.70:
        text = text.lower()
    elif roll < 0.85:
        text = text[0].upper() + text[1:]
    if rng.random() < 0.30:
        text = text.rstrip("?.,!")
    return text

def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", NORMALIZE_RE.sub(" ", text.lower())).strip()

def generate(total: int, seed: int = SEED) -> list[tuple[str, str, int]]:
    rng = random.Random(seed)
    per_intent = total // len(INTENTS)
    seen: set[str] = set()
    rows: list[tuple[str, str, int]] = []
    for intent in INTENTS:
        templates = TEMPLATES[intent]
        made = 0
        attempts = 0
        while made < per_intent:
            attempts += 1
            if attempts > per_intent * 400:
                raise RuntimeError(f"{intent}: cannot reach {per_intent} unique rows")
            tid = made % len(templates) if rng.random() < 0.5 else rng.randrange(len(templates))
            tpl = templates[tid]
            text = finalize(paraphrase(fill(tpl, rng), rng), rng)
            key = normalize(text)
            if len(key) < 3 or key in seen:
                continue
            seen.add(key)
            rows.append((text, intent, tid))
            made += 1
    rng.shuffle(rows)
    return rows

def grouped_split(rows: list[tuple[str, str, int]], seed: int = SEED) -> dict[str, list[tuple[str, str, int]]]:
    """Split by TEMPLATE, not by row: a test template never appears in train.

    Row-level splits on template-generated text look near-perfect and prove nothing.
    """
    rng = random.Random(seed + 1)
    groups: dict[tuple[str, int], list[tuple[str, str, int]]] = {}
    for row in rows:
        groups.setdefault((row[1], row[2]), []).append(row)
    out: dict[str, list[tuple[str, str, int]]] = {"train": [], "val": [], "test": []}
    for intent in INTENTS:
        keys = [k for k in groups if k[0] == intent]
        rng.shuffle(keys)
        n_test = max(1, round(len(keys) * 0.10))
        n_val = max(1, round(len(keys) * 0.10))
        for key in keys[:n_test]:
            out["test"] += groups[key]
        for key in keys[n_test:n_test + n_val]:
            out["val"] += groups[key]
        for key in keys[n_test + n_val:]:
            out["train"] += groups[key]
    for split in out.values():
        rng.shuffle(split)
    return out

def write_csv(path: Path, rows: list[tuple[str, str, int]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["text", "intent"])
        writer.writerows((text, intent) for text, intent, _ in rows)

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=10000)
    ap.add_argument("--outdir", type=Path, default=Path(__file__).resolve().parents[1])
    ap.add_argument("--seed", type=int, default=SEED)
    args = ap.parse_args()

    rows = generate(args.n, args.seed)
    outdir: Path = args.outdir
    outdir.mkdir(parents=True, exist_ok=True)

    stem = f"dataset_intent_laundry_{len(rows)//1000}k"
    write_csv(outdir / f"{stem}.csv", rows)
    with (outdir / f"{stem}.jsonl").open("w", encoding="utf-8") as fh:
        for text, intent, tid in rows:
            fh.write(json.dumps({"text": text, "intent": intent, "template_id": tid}, ensure_ascii=False) + "\n")

    splits = grouped_split(rows, args.seed)
    splitdir = outdir / "splits"
    splitdir.mkdir(exist_ok=True)
    for name, part in splits.items():
        write_csv(splitdir / f"{stem}_{name}.csv", part)

    counts = {i: sum(1 for _, label, _ in rows if label == i) for i in INTENTS}
    stats = {
        "rows": len(rows),
        "unique_normalized": len({normalize(t) for t, _, _ in rows}),
        "per_intent": counts,
        "split_sizes": {k: len(v) for k, v in splits.items()},
        "split_policy": "grouped by template (test templates unseen in train)",
        "held_out_templates_per_intent": {
            i: len({t for _, lab, t in splits["test"] if lab == i}) for i in INTENTS
        },
        "avg_chars": round(sum(len(t) for t, _, _ in rows) / len(rows), 1),
        "seed": args.seed,
    }
    (outdir / f"{stem}.stats.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")

    assert stats["unique_normalized"] == stats["rows"], "duplicate rows in output"
    leftovers = [t for t, _, _ in rows if "{" in t or "  " in t or DUP_RE.search(t)]
    assert not leftovers, f"render artifacts: {leftovers[:5]}"
    assert set(counts) == set(INTENTS), "intent label drift"
    assert sum(len(v) for v in splits.values()) == len(rows), "split lost rows"
    print(json.dumps(stats, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
