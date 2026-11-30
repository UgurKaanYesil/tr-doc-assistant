"""Üç deney: dile göre token sayısı, temperature'ın çeşitliliğe etkisi, max_tokens ile kesilme."""

from first_call import ask


def user(text):
    """Tek bir kullanıcı mesajından oluşan messages listesi."""
    return [{"role": "user", "content": text}]


# --- 1. Token: aynı anlam, iki dil ---
print("=== 1. Token ===")
sentences = [
    "Kitaplarımızdan hangisini okumak istersin?",
    "Which of our books would you like to read?",
]
for sentence in sentences:
    data = ask(user(sentence), max_tokens=1)  # cevapla ilgilenmiyoruz, sadece prompt sayısı
    print(f"{data['usage']['prompt_tokens']:>3} token  |  {sentence}")


# --- 2. Temperature: aynı soru, üçer tekrar ---
print("\n=== 2. Temperature ===")
prompt = "Bir yazılım testçisine tek cümlelik bir motivasyon sözü yaz."
for temperature in [0, 1.0]:
    answers = []
    for i in range(3):
        data = ask(user(prompt), temperature=temperature, max_tokens=100)
        answer = data["choices"][0]["message"]["content"].strip()
        answers.append(answer)
        print(f"temp={temperature}  #{i + 1}: {answer}")
    print(f"-> temp={temperature} için {len(set(answers))} farklı cevap (3 denemede)\n")


# --- 3. Kesilme: uzun cevap, az token ---
print("=== 3. Kesilme ===")
data = ask(user("Python programlama dilinin tarihini ayrıntılı olarak anlat."), max_tokens=20)
choice = data["choices"][0]
print("finish_reason:", choice["finish_reason"])
print("Cevap:", choice["message"]["content"])
