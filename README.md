# tr-doc-assistant

## Kurulum

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Proje kökünde bir `.env` dosyası oluştur ve içine NVIDIA API anahtarını yaz: `NVIDIA_API_KEY=nvapi-...` Bu dosya `.gitignore`'da olduğu için repoya girmez.

## Öğrendiklerim

### Adım 1: İlk API istekleri (`experiments/`)

İlk adımda NVIDIA'nın OpenAI uyumlu chat completions API'sine `httpx` ile istek attım. API anahtarını `.env` dosyasından ortam değişkeni olarak okudum. Cevabın JSON yapısında `choices[0].message.content`, `finish_reason` ve `usage` alanlarını buldum. Dokümandaki Llama modeli kullanımdan kalkmıştı (410). Modeller listesinde görünen her modelin hesabımda erişilebilir olmadığını da gördüm (404). Reasoning modellerinde `max_tokens` bütçesinin büyük kısmı gizli düşünmeye gidebiliyor ve cevap boş gelebiliyor. Bu yüzden düşünmesi kapatılabilen Nemotron'a geçtim. Deneylerde üç şey gördüm: Aynı anlamdaki Türkçe cümle İngilizcesinden daha fazla token tutuyor (32'ye karşı 26), yani daha pahalı. `temperature=0` aynı cevabı tekrar veriyor, `1.0` ise çeşitlilik getirirken Türkçe kalitesini bozuyor. `max_tokens` yetmediğinde cevap yarıda kesiliyor ve `finish_reason` `length` oluyor. Ayrıntılar: [experiments/notes.md](experiments/notes.md).
