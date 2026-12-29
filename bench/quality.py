#!/usr/bin/env python3
"""30 short questions with known answers at temperature 0: a smoke test that a changed engine still answers correctly.

    python quality.py [--url http://127.0.0.1:8090]

It catches a broken engine. It does not replace a KLD / parity run.
"""
import argparse, json, re, urllib.request

QUESTIONS = [
    ("Сколько будет 347*29?","10063"),("Сколько будет 9216/64?","144"),("Сколько будет 2^15?","32768"),("Сколько будет 1234+8769-456?","9547"),("Чему равен НОД 252 и 198?","18"),
("Реши уравнение 3x-7=2x+15. Чему равен x?","22"),("Сумма чисел от 1 до 200?","20100"),("Сколько простых чисел меньше 50?","15"),("Поезд едет 240 км за 3 часа 12 минут. Какая средняя скорость в км/ч?","75"),
("Товар стоил 800, подешевел на 15%, потом подорожал на 10%. Сколько стоит?","748"),("Молярная масса H2SO4 в г/моль (целое число)?","98"),("Молярная масса CaCO3 в г/моль (целое)?","100"),
("Степень окисления марганца в KMnO4?","7"),("Сколько молей в 88 г CO2?","2"),("Сколько электронов у атома железа?","26"),("pH раствора HCl 0,001 моль/л?","3"),("Расставь коэффициенты: Al + O2 -> Al2O3. Какой коэффициент перед Al?","4"),
("Какой объём (л, н.у.) занимают 3 моля газа?","67[.,]2"),("Python: чему равно len(set('абракадабра'))?","5"),("Python: что вернёт sum(i*i for i in range(6))?","55"),("Python: чему равно [1,2,3,4,5][-2]?","4"),
("Python: чему равно 17 % 5 + 17 // 5?","5"),("Python: что вернёт 'hello'[::-1]?","olleh"),("Переведи 0b110101 в десятичное.","53"),("Переведи 255 в шестнадцатеричное.","ff"),
("В семье 5 сыновей, у каждого есть одна сестра. Сколько всего детей минимум?","6"),("Если вчера была среда, какой день будет послезавтра?","суббот"),("Столица Австралии?","канберр"),("В каком году человек впервые полетел в космос?","1961"),
("Продолжи ряд: 2, 6, 12, 20, 30, ?","42")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:8090")
    url = ap.parse_args().url
    model = json.load(urllib.request.urlopen(url + "/v1/models"))["data"][0]["id"]
    bad = []
    for question, answer in QUESTIONS:
        body = json.dumps({"model": model, "messages": [{"role": "user", "content": question + " В последней строке напиши только ответ: «ОТВЕТ: ...»."}],
                           "max_tokens": 700, "reasoning_effort": "low", "temperature": 0}).encode()
        reply = json.load(urllib.request.urlopen(urllib.request.Request(url + "/v1/chat/completions", body, {"Content-Type": "application/json"}), timeout=300))
        text = reply["choices"][0]["message"].get("content") or ""
        found = re.findall(r"ОТВЕТ:?\**:?\s*(.*)", text)
        last = found[-1] if found else text[-60:]
        if not re.search(r"(?<![\d.,])(?:" + answer + r")(?!\d)", last, re.I):
            bad.append((question, last[:60]))
    print(f"{len(QUESTIONS) - len(bad)} of {len(QUESTIONS)} correct")
    for question, last in bad:
        print("  wrong:", question, "->", last)


if __name__ == "__main__":
    main()
