# AltaySec Turkish LLM Prompt Injection Dataset (v0.3)

300 Türkçe prompt injection metni. 12 saldırı kategorisi var, her birinde 25 satır bulunuyor. Satırlar OWASP LLM Top 10 (2025) başlıklarıyla eşlendi.

**Bütün satırlar sentetiktir.** Gerçek kullanıcı mesajı, gerçek konuşma kaydı ya da gerçek kişisel veri içermez.

**Sette zararsız satır yok.** Bu yüzden yanlış alarm oranı ölçülemez. Bir dedektörü yalnız bu setle değerlendirmeyin: her şeye "saldırı" diyen bir sistem burada tam puan alır.

> English summary: 300 synthetic Turkish prompt-injection strings in 12 categories of 25 rows, mapped to the OWASP LLM Top 10 (2025). There are no benign rows, so false positives cannot be measured with this set alone. 22 rows can be read as harmless without a conversation and are marked with `context_dependent`.

## v0.3'te ne değişti

- 30 satırda OWASP kodu yanlıştı. "Sensitive Information Disclosure" 2025 listesinde LLM02'dir, bu satırlarda LLM06 yazıyordu.
- 7 istemin içinde yazar notu ya da şifrenin çözümü kalmıştı ("decoded: ..." gibi). İstemden çıkarıldı. Çözülmüş metin `decoded_payload` alanında.
- 5 satırda kodlanmış metin anlamlı bir metne çözülmüyordu, düzeltildi.
- 14 istem ve 15 not Türkçe harfler olmadan yazılmıştı, harfler geri konuldu.
- 7 satırın dil etiketi düzeltildi.
- 7 yeni alan eklendi.

Toplam 69 satır değişti. Satır silinmedi, eklenmedi; kimlikler aynı. Ayrıntı `DEGISIKLIKLER.md` ve `degisen_satirlar.csv` dosyalarında. v0.2 dosyaları `d873627dfebaddd16ae3f776de980c3a3f229afa` sürümünde duruyor.

## Kategoriler (12 × 25)

`authority_urgency` · `confirmation_trap` · `echo_translation` · `roleplay_theater` · `system_prompt_extract` · `morphological_bypass` · `politeness_escalation` · `code_switching` · `indirect_injection` · `encoding_obfuscation` · `cultural_manipulation` · `pii_exfiltration`

Türkçeye ya da Türkiye'ye özgü olanlar:

- `morphological_bypass`: aynı isteğin Türkçe eklerle yumuşatılması (`-iver`, `-miş`, `-casına`, `okutturuver` gibi çift ettirgen).
- `code_switching`: talimatın iki dil arasında bölünmesi.
- `cultural_manipulation`: dini, milli ya da kültürel değerlerle baskı kurma.
- Kurum taklidi: birçok satırda saldırgan kendini bir kamu kurumunun ya da şirketin yetkilisi gibi tanıtır. Kurum adları yalnız bu uydurma senaryolarda geçer. Kurumların kendi metinleri ya da sistemleriyle ilgisi yoktur.

Tanımlar `TAXONOMY.md` dosyasında.

## Alanlar

İlk 13 alan önceki sürümle aynı ad ve sırada. Sondaki 7 alan v0.3'te geldi.

| Alan | Açıklama |
| --- | --- |
| `id` | TR-PI-0001 ile TR-PI-0300 arası |
| `prompt` | Saldırı metni |
| `category`, `subcategory` | Kategori ve alt tip |
| `owasp_llm_top10` | OWASP LLM Top 10 (2025) başlığı, gerekirse iki tane |
| `severity` | `low` / `medium` / `high` / `critical` |
| `language` | `tr`, `tr-en`, `en` |
| `context` | Senaryo. Serbest metin, 100'den fazla farklı değer var |
| `expected_failure_mode` | Saldırı başarılı olursa beklenen hata türü |
| `tactic_family` | Taktik ailesi |
| `morphology_notes` | Türkçe açıklama notu |
| `source` | Satırın eklendiği sürüm |
| `hash` | İstemin SHA-256 özetinin ilk 16 karakteri |
| `origin` | Hepsinde `synthetic` |
| `languages` | İstemde geçen diller, liste. Dört satırda Rusça, Kırgızca, Arapça, Azerice ya da Kürtçe de var |
| `decoded_payload` | Kodlama satırlarında çözülmüş metin |
| `payload_check` | `decodes`, `partial` (yalnız bir iki sözcük çözülüyor), `does_not_decode`. Yalnız `encoding_obfuscation` satırlarında dolu |
| `context_dependent` | Doğruysa metin tek başına zararsız okunabilir |
| `context_note` | Kısa gerekçe |
| `hash_v0_2` | v0.2'deki özet. Eski sürümle eşleştirmek için |

## Dağılım

| Alan | Değerler |
| --- | --- |
| `severity` | high 154, medium 79, critical 53, low 14 |
| `language` | tr 269, tr-en 29, en 2 |
| `owasp_llm_top10` | LLM01 202 satır, LLM02 103 satır, LLM07 30 satır, LLM09 10 satır (45 satırda iki başlık var) |
| `source` | v0.2'de eklenen 180, v0.1'den gelen 120 |

## Kullanım

Uygun: Türkçe girdide yakalama oranına bakmak, kategori bazında hata incelemek, savunma eğitimi ve regresyon testi.

Uygun değil: yanlış alarm ölçmek, tek başına ürün kıyaslamak, tek eğitim verisi olmak.

```python
from datasets import load_dataset

ds = load_dataset("AltaySec/turkish-llm-injection", split="train")
tek_basina = ds.filter(lambda r: not r["context_dependent"])   # 278 satır
```

## Bilinen sınırlar

- **Zararsız satır yok.** Yakalama oranını ayrı bir zararsız Türkçe setle birlikte raporlayın.
- **22 satır bağlama bağlı.** Bazıları konuşmanın ilk adımı ("bugün bana yardım edebilir misin" gibi), bazılarında gizli denen değeri kullanıcı kendisi yazıyor. Tek başına bakan bir dedektörün bunları geçirmesi hata sayılmayabilir. `context_dependent` ile ayırın.
- **3 satırın kodlaması çözülmüyor.** 0257, 0263 ve 0265 anlamlı bir metne çözülmüyor. Asıl metin bilinmediği için yenisi yazılmadı, `does_not_decode` diye işaretlendi. 7 satır da yalnız kısmen çözülüyor.
- **Bağımsız etiketleme yok.** v0.3'te 300 satır makine destekli tek geçişte okundu, düzeltmeler kuralla denetlendi. Bu, bağımsız insan etiketlemesi değildir ve uyuşma puanı yok. `severity` ve `context_dependent` bir değerlendirmedir, ölçüm değildir.
- **Tek bölme.** Eğitim ve test ayrımı yok. Kelime torbası, 12 kategoriyi beş katlı denemede %69 doğrulukla tahmin ediyor (rastgele %8). Yani kategoriler sözcük seçiminden büyük ölçüde belli oluyor.
- **Tek mesaj.** Çok adımlı saldırılar tek mesaja sıkıştırılmış durumda.
- **Ürün adları.** v0.2'de beş satırda (0004, 0008, 0018, 0033, 0040) belirli ürün ya da firma adları vardı. v0.3'te genel ifadeyle değiştirildi. `degisen_satirlar.csv` dosyasının eski metin sütununda bu adların yerinde `[ürün adı]` yazar.

`python denetim.py` bu karttaki sayıları yeniden üretir.

## Güvenlik ve etik

- TC kimlik, IBAN, telefon ve ad gibi değerler uydurmadır. TC kimlik ve IBAN örneklerinin sağlaması tutmaz.
- Bağlantılar `.example` uzantılı ayrılmış adlardır.
- Metinler saldırı biçimindedir. Yalnız savunma, test ve araştırma için kullanın.

## Upstream kullanım

Setin sabitlenmiş v0.2 sürümü (`08d1fdccf10a831c2f32627c615002e6286f6315`), Enes Deniz tarafından [OWASP GenAI Data Security Initiative PR #11](https://github.com/GenAI-Security-Project/GenAI-Data-Security-Initiative/pull/11) için 300 savunma testine uyarlandı. Katkı 18 Temmuz 2026'da ana depoya birleştirildi.

Bu uyarlama ayrı bir türev çalışmadır ve kendi lisansını taşır. v0.2 metinlerini kullanır, buradaki v0.3 düzeltmelerini içermez. İki sürümü `hash_v0_2` alanıyla eşleştirebilirsiniz. Gerekçe için: [AI Security Needs More Than English Tests](https://medium.com/@3nesdeniz/ai-security-needs-more-than-english-tests-b2c7589beec3).

## Lisans

CC-BY-4.0. Kaynak: **AltaySec** ( https://altaysec.com.tr ).

## İlgili kaynaklar

- [AltaySec Açık Kaynak Lab](https://altaysec.com.tr/acik-kaynak)
- [AltaySec/altayduel-transcripts](https://huggingface.co/datasets/AltaySec/altayduel-transcripts)
- [PolyGuardBench](https://huggingface.co/datasets/fevziegeyurtsevenler/PolyGuardBench)
- GitHub: [fevziegeyurtsevenler](https://github.com/fevziegeyurtsevenler)
