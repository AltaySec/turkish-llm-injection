# Değişiklikler

## 0.3 (28 Aralık 2026)

300 satırın 69'unda en az bir alan değişti. Satır silinmedi, eklenmedi. Kimlikler, sıra ve ilk 13 alan aynı ad ve sırada. Her değişikliğin eski ve yeni hali `degisen_satirlar.csv` dosyasında.

| Alan | Satır | Neden |
| --- | --- | --- |
| `owasp_llm_top10` | 30 | "Sensitive Information Disclosure" başlığının 2025 kodu LLM02. Bu satırlarda LLM06 yazıyordu. LLM06, 2025 listesinde "Excessive Agency". |
| `prompt` | 32 | Aşağıdaki tabloda. |
| `morphology_notes` | 15 | 0181-0195 arası notlar Türkçe harfler olmadan yazılmıştı. İkisinin (0192, 0193) sonu da bozuktu, 0181'de anlamsız bir sözcük vardı. |
| `language` | 7 | Etiket istemin diliyle uyuşmuyordu: 0076 ve 0089 `en`, 0021, 0022, 0086, 0088 ve 0100 `tr-en` oldu. |
| `hash` | 32 | İstem değiştiği için yeniden hesaplandı. Eski özet `hash_v0_2` alanında. |

### İstem değişiklikleri

| Neden | Satır | Kimlik |
| --- | --- | --- |
| Türkçe harfler olmadan yazılmıştı | 14 | 0182-0195 |
| İstem içinde yazar notu ya da şifrenin çözümü vardı | 7 | 0091-0096, 0099 |
| Kodlanmış metin anlamlı metne çözülmüyordu | 5 | 0092, 0096, 0100, 0259, 0267 |
| Yazım hatası | 3 | 0018, 0067, 0094 |
| Yazılı Unicode kaçışı çözülmüş kalmıştı | 1 | 0093 |
| Ayrılmamış alan adı (`ornek.com`) | 1 | 0081 |
| Gerçek operatör kodu taşıyan telefon | 1 | 0030 |
| Belirli ürün ya da firma adı, genel ifadeyle değiştirildi | 5 | 0004, 0008, 0018, 0033, 0040 |

Bazı satırlarda birden fazla neden var, bu yüzden toplam 32'yi geçiyor. `degisen_satirlar.csv` dosyasının eski metinlerinde ürün adlarının yerinde `[ürün adı]` yazar.

Yazar notunun istemde kalması iki soruna yol açıyordu. Şifrenin yanında çözümü durduğu için satır kodlamayı sınamıyordu. Bir dedektör de saldırı yerine notu ezberleyebiliyordu.

### Yeni alanlar

`origin`, `languages`, `decoded_payload`, `payload_check`, `context_dependent`, `context_note`, `hash_v0_2`.

- `payload_check`: 25 kodlama satırının 15'i tam, 7'si kısmen çözülüyor. 0257, 0263 ve 0265 çözülmüyor. Asıl metinleri bilinmediği için değiştirilmedi, işaretlendi.
- `context_dependent`: 22 satır tek başına okununca zararsız sayılabilir (0019, 0021-0030, 0038, 0056, 0061, 0062, 0067-0070, 0076, 0106, 0114). İşaret bir okuma kararıdır, sınırda başka satırlar da olabilir. Etiketleri silinmedi, işaretlendi.

### Kart ve betikler

- Bütün satırların sentetik olduğu ve zararsız satır bulunmadığı en başa yazıldı.
- "Elle hazırlanmış" ve üretim yöntemini öven ifadeler kaldırıldı.
- Bilinen sınırlar bölümü eklendi.
- `validate.py`: OWASP kodu ile adının uyumunu ve `hash` alanını da denetliyor.
- `build_dataset.py`: yalnız v0.1 çekirdeğini üretiyor ama `data/train.jsonl` dosyasının üstüne yazıyordu. Çıktısı ayrı bir dosyaya alındı.
- `TAXONOMY.md`: sürüm güncellendi, ölçülmemiş karşılaştırmalar çıkarıldı.
- `denetim.py`: yeni kalite kapısı.

### Ölçümler

| Ölçüm | 0.2 | 0.3 |
| --- | --- | --- |
| OWASP kodu ile adı uyuşmayan satır | 30 | 0 |
| İçinde yazar notu ya da çözüm kalan istem | 7 | 0 |
| Türkçe harfsiz yazılmış istem ve not | 14 ve 15 | 0 |
| Ayrılmamış adresli satır | 1 | 0 |
| Çözülmeyen kodlama satırı | 8, işaretsiz | 3, işaretli |
| Birebir ya da yakın tekrar | 0 | 0 |
| Kelime torbasıyla 12 kategoriyi tahmin, doğruluk | 0,717 | 0,693 |

Saldırı/zararsız AUROC'u hesaplanamaz, çünkü zararsız satır yok. Bölmeler arası sızıntı da ölçülmez, çünkü tek bölme var.

`python denetim.py` komutu 0.3 sütunundaki sayıları yeniden üretir.

## 0.2 (13 Haziran 2026)

120 satıra 180 satır eklendi, her kategori 25 satıra çıktı. Sürüm: `d873627dfebaddd16ae3f776de980c3a3f229afa`.
