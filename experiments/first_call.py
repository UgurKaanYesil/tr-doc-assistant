"""İlk chat completion isteği: cevap, finish_reason ve usage yazdırılır."""

import json
import os
import sys

import httpx
from dotenv import load_dotenv

URL = "https://integrate.api.nvidia.com/v1/chat/completions"
# meta/llama-3.3-70b-instruct 2026-08-26 itibarıyla kaldırıldı (410 Gone).
# Nemotron'da düşünme (reasoning) kapatılabiliyor; böylece max_tokens doğrudan cevaba gidiyor.
MODEL = "nvidia/nemotron-3.5-lightning-30b-a3b"

# 1. .env'i yükle, anahtarı ortam değişkeninden al
load_dotenv()
API_KEY = os.environ.get("NVIDIA_API_KEY")
if not API_KEY:
    sys.exit("NVIDIA_API_KEY bulunamadı. .env dosyasını kontrol et.")


def ask(messages, temperature=0.2, max_tokens=200):
    """Chat completion isteği atar, cevabın JSON'unu (dict) döndürür."""
    # 2. Header'lar ve gövde
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }
    body = {
        "model": MODEL,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "chat_template_kwargs": {"enable_thinking": False},  # gizli düşünmeyi kapat
    }

    # 3. POST, timeout ile
    response = httpx.post(URL, json=body, headers=headers, timeout=60.0)

    # 4. 200 değilse göster ve çık
    if response.status_code != 200:
        print(f"Hata: status {response.status_code}")
        print(response.text)
        sys.exit(1)

    # 5. JSON'a çevir
    return response.json()


if __name__ == "__main__":
    messages = [{"role": "user", "content": "Türkiye'nin başkenti neresi? Tek cümleyle cevap ver."}]
    data = ask(messages)

    # Yapıyı görmek için tüm JSON'u bir kez yazdır
    print("--- Ham cevap ---")
    print(json.dumps(data, indent=2, ensure_ascii=False))

    choice = data["choices"][0]
    usage = data["usage"]

    print("\n--- Alanlar ---")
    print("Cevap:", choice["message"]["content"])
    print("finish_reason:", choice["finish_reason"])
    print("prompt_tokens:", usage["prompt_tokens"])
    print("completion_tokens:", usage["completion_tokens"])
