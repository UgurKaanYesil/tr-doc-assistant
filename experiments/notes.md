# Deney Notları

## 1. `first_call.py`: İlk istek

### Model seçimi
- Dokümandaki `meta/llama-3.3-70b-instruct` artık yok. API `410 Gone` döndü: model 2026-08-26 itibarıyla kullanımdan kaldırılmış.
- `google/gemma-3-12b-it` modeller listesinde (`GET /v1/models`) görünüyor ama bu hesapta `404 Not Found` verdi. **Listede olmak, erişilebilir olmak anlamına gelmiyor.**
- `z-ai/glm-5.3-flash` ve `minimaxai/minimax-m3.1-flash` 60 saniyede cevap vermedi (timeout).
- İlk çalışan model `mistralai/mistral-large-4-1t-a52b` oldu.
- Hata yakalama kodu (status 200 değilse kodu ve gövdeyi yazdırıp çık) bu 410 ve 404 hatalarında doğru çalıştı.

### Sonuç (Mistral ile)
Prompt: "Türkiye'nin başkenti neresi? Tek cümleyle cevap ver."
```
Cevap: Türkiye'nin başkenti Ankara'dır.
finish_reason: stop
prompt_tokens: 31
completion_tokens: 186
```

### Reasoning modeli tuzağı
- Mistral bir reasoning modeli. Cevaptan önce gizli bir düşünme yazıyor (`reasoning_content`).
- 186 completion token'ın 176'sı düşünmeye gitti (`usage.completion_tokens_details.reasoning_tokens`). Cevabın kendisi yalnızca yaklaşık 10 token.
- `max_tokens=20` ile bütün bütçe düşünmeye harcandı: `finish_reason: length` ve `content: null`.
- Mistral'de düşünmeyi kapatmak için şunları denedim, hiçbiri işe yaramadı:
  - `reasoning_effort: "none"` → 400 hatası
  - `reasoning_effort: "low"` → düşünmeye devam etti
  - `chat_template_kwargs.enable_thinking: false` → yok sayıldı
  - `reasoning: false` → 400 hatası

### Model değişikliği
- Model `nvidia/nemotron-3.5-lightning-30b-a3b` yapıldı ve istek gövdesine `"chat_template_kwargs": {"enable_thinking": False}` eklendi. Böylece `reasoning_tokens: 0` oluyor ve `max_tokens` doğrudan cevaba gidiyor.
- Nemotron'da düşünmeyi `/no_think` system mesajıyla kapatmak işe yaramadı.
- Aynı soru Nemotron ile soruldu:
  ```
  Cevap: Türkiye'nin başkenti Ankara'dır.
  finish_reason: stop
  prompt_tokens: 36
  completion_tokens: 12
  ```

---

## 2. `token_temp.py`: Token, temperature ve kesilme

Model: `nvidia/nemotron-3.5-lightning-30b-a3b`, düşünme kapalı.

### Token: aynı anlam, iki dil
```
 32 token  |  Kitaplarımızdan hangisini okumak istersin?
 26 token  |  Which of our books would you like to read?
```
- Aynı anlamdaki Türkçe cümle 6 token daha fazla tuttu.
- Bu sayılara sohbet şablonunun sabit ek token'ları da dahil. Ek iki cümle için aynı olduğundan aradaki 6 token'lık fark gerçek.
- Sebep: Tokenizer ağırlıklı olarak İngilizce metinle eğitildiği için "Kitaplarımızdan" gibi ekli Türkçe kelimeler birkaç parçaya bölünüyor.
- **Sonuç:** Türkçe metin hem daha pahalıya geliyor hem de bağlam penceresini daha hızlı dolduruyor.

### Temperature: aynı soru, üçer tekrar
Prompt: "Bir yazılım testçisine tek cümlelik bir motivasyon sözü yaz."

| temperature | Farklı cevap (3 denemede) |
|---|---|
| 0 | 1 |
| 1.0 | 3 |

- `temp=0` ile üç denemede de aynı cevap geldi: "Kaliteyi bir hedef değil, bir vizyon haline getirin."
- `temp=1.0` ile üç farklı cevap geldi:
  1. Hedefimize her testi mükemmel bir keşif edin ki, hatalar bize yol gösterir.
  2. Kalitenin tek doğru yolu yoktur; sadece testte etmek vardır.
  3. Başka bir hatayı bulup, bir sonraki kullanıcının daha güzel bir gün geçirmesini sağlamak.
- **Sonuç:** Yüksek temperature çeşitlilik getiriyor ama Türkçe dil kalitesini düşürüyor ("testte etmek", "keşif edin ki" gibi).

### Kesilme: uzun cevap, az token
Prompt: "Python programlama dilinin tarihini ayrıntılı olarak anlat." (`max_tokens=20`)
```
finish_reason: length
Cevap: Python programlama dilinde tarih ve zaman işlemleri, **`datetime`** modülü
```
- Cevap 20 token'da yarıda kesildi ve `finish_reason` `length` oldu.
- Yan bulgu: Model "tarihini" kelimesini "dilin tarihçesi" yerine "tarih/zaman işlemleri" olarak anladı. Türkçede kelimelerin birden fazla anlama gelmesi modeller için zorlayıcı.

### Kod notları
- `user(text)` yardımcı fonksiyonu her seferinde `[{"role": "user", "content": ...}]` yazmayı önlüyor.
- Token deneyinde `max_tokens=1` kullanıldı. Orada cevapla ilgilenmiyoruz, sadece `prompt_tokens` değerine bakıyoruz.
- Farklı cevap sayısı `len(set(answers))` ile bulunuyor. Set aynı elemanları tek sayar.
