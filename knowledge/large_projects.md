# Katta loyiha

Kichik model ham katta dasturni bitta javobda yozolmaydi. Tartib:

1. Avval tuzilmani ayt: papkalar va fayllar.
2. Tayyor tur bo'lsa scaffold_project ishlat.
   - finance: hisob, kirim/chiqim, kategoriya, hisobot, SQLite
3. Yo'q bo'lsa har bir faylni alohida write_file qil.
4. Har fayldan keyin py_compile.
5. Input so'ramaydigan buyruqni run_file args bilan tekshir.
6. Katta faylni read_file start/end bilan bo'lib o'qi.
7. Tuzatishni edit_file bilan qil, butun faylni qayta yozma.

## Moliya prototipi

- add-account
- add-tx (manfiy chiqim, musbat kirim)
- accounts, txs, report
- finance.db lokal SQLite

Bu bank emas. Kartadan pul yechmaydi. Faqat o'z kompyuteringdagi daftar.

## Katta kodni o'qish

read_file path, start, end. Bir safar 200 satrdan oshirma.
search_files bilan funksiya nomini top, keyin shu satrlarni o'qi.

## Modulli tuzilma

main.py faqat buyruq qabul qiladi. Hisob-kitob service.py da. Bazaga faqat db.py tegadi.
