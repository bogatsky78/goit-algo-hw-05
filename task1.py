import timeit
import os

# Алгоритм Кнута-Морріса-Пратта
def compute_lps(pattern):
    lps = [0] * len(pattern)
    length = 0
    i = 1

    while i < len(pattern):
        if pattern[i] == pattern[length]:
            length += 1
            lps[i] = length
            i += 1
        else:
            if length != 0:
                length = lps[length - 1]
            else:
                lps[i] = 0
                i += 1

    return lps

def kmp_search(main_string, pattern):
    M = len(pattern)
    N = len(main_string)

    lps = compute_lps(pattern)

    i = j = 0

    while i < N:
        if pattern[j] == main_string[i]:
            i += 1
            j += 1
        elif j != 0:
            j = lps[j - 1]
        else:
            i += 1

        if j == M:
            return i - j

    return -1


# Алгоритм Боєра-Мура
def build_shift_table(pattern):
    table = {}
    length = len(pattern)
    # Для кожного символу в підрядку встановлюємо зсув рівний довжині підрядка
    for index, char in enumerate(pattern[:-1]):
        table[char] = length - index - 1
    # Якщо символу немає в таблиці, зсув буде дорівнювати довжині підрядка
    table.setdefault(pattern[-1], length)
    return table

def boyer_moore_search(text, pattern):
    # Створюємо таблицю зсувів для патерну (підрядка)
    shift_table = build_shift_table(pattern)
    i = 0 # Ініціалізуємо початковий індекс для основного тексту

    # Проходимо по основному тексту, порівнюючи з підрядком
    while i <= len(text) - len(pattern):
        j = len(pattern) - 1 # Починаємо з кінця підрядка

        # Порівнюємо символи від кінця підрядка до його початку
        while j >= 0 and text[i + j] == pattern[j]:
            j -= 1 # Зсуваємось до початку підрядка

        # Якщо весь підрядок збігається, повертаємо його позицію в тексті
        if j < 0:
            return i # Підрядок знайдено

        # Зсуваємо індекс i на основі таблиці зсувів
        # Це дозволяє "перестрибувати" над неспівпадаючими частинами тексту
        i += shift_table.get(text[i + len(pattern) - 1], len(pattern))

    # Якщо підрядок не знайдено, повертаємо -1
    return -1

# Алгоритм Рабіна-Карпа
def polynomial_hash(s, base=256, modulus=101):
    n = len(s)
    hash_value = 0
    for i, char in enumerate(s):
        power_of_base = pow(base, n - i - 1) % modulus
        hash_value = (hash_value + ord(char) * power_of_base) % modulus
    return hash_value

def rabin_karp_search(main_string, substring):
    # Довжини основного рядка та підрядка пошуку
    substring_length = len(substring)
    main_string_length = len(main_string)
    
    # Базове число для хешування та модуль
    base = 256 
    modulus = 101  
    
    # Хеш-значення для підрядка пошуку та поточного відрізка в основному рядку
    substring_hash = polynomial_hash(substring, base, modulus)
    current_slice_hash = polynomial_hash(main_string[:substring_length], base, modulus)
    
    # Попереднє значення для перерахунку хешу
    h_multiplier = pow(base, substring_length - 1) % modulus
    
    # Проходимо крізь основний рядок
    for i in range(main_string_length - substring_length + 1):
        if substring_hash == current_slice_hash:
            if main_string[i:i+substring_length] == substring:
                return i

        if i < main_string_length - substring_length:
            current_slice_hash = (current_slice_hash - ord(main_string[i]) * h_multiplier) % modulus
            current_slice_hash = (current_slice_hash * base + ord(main_string[i + substring_length])) % modulus
            if current_slice_hash < 0:
                current_slice_hash += modulus

    return -1


if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))

    with open(os.path.join(base_dir, "стаття1.txt"), encoding="utf-8") as f:
        text1 = f.read()
    with open(os.path.join(base_dir, "стаття2.txt"), encoding="utf-8") as f:
        text2 = f.read()

    tests = [
        ("Стаття 1", text1, "двійковий пошук",       "сонячний літній день"),
        ("Стаття 2", text2, "рекомендаційна система", "свіжий морський вітер"),
    ]

    algorithms = [
        ("Boyer-Moore", boyer_moore_search),
        ("KMP",         kmp_search),
        ("Rabin-Karp",  rabin_karp_search),
    ]

    N = 200
    results = {}

    for article, text, existing, fake in tests:
        results[article] = {}
        print(f"\n{'='*55}")
        print(f" {article}")
        print(f"{'='*55}")
        for label, pattern in [("існуючий", existing), ("вигаданий", fake)]:
            print(f"\n  Підрядок ({label}): \"{pattern}\"")
            best_time = None
            best_algo = None
            for algo_name, algo in algorithms:
                t = timeit.timeit(lambda a=algo, p=pattern, tx=text: a(tx, p), number=N)
                ms = t / N * 1000
                print(f"    {algo_name:<14} {t:.4f} с  (~{ms:.4f} мс/виклик)")
                if best_time is None or t < best_time:
                    best_time = t
                    best_algo = algo_name
            results[article][label] = (best_algo, best_time / N * 1000)
            print(f"    -> Найшвидший: {best_algo}")

    print(f"\n{'='*55}")
    print(" ПІДСУМОК")
    print(f"{'='*55}")
    totals = {}
    for article, data in results.items():
        for label, (algo, ms) in data.items():
            totals[algo] = totals.get(algo, 0) + ms
        print(f"\n  {article}:")
        for label, (algo, ms) in data.items():
            print(f"    {label:<10}: {algo} ({ms:.4f} мс)")
    overall_best = min(totals, key=totals.get)
    print(f"\n  Найшвидший загалом: {overall_best}")
