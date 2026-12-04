# -*- coding: utf-8 -*-
"""
Построение UML-диаграммы последовательности взаимодействия
клиента и сервера (TCP). Все подписи — на русском языке.
"""

import os
from PIL import Image, ImageDraw, ImageFont

ШИРИНА, ВЫСОТА = 1300, 1020


def шрифт(размер, жирный=False):
    имя = "C:/Windows/Fonts/arialbd.ttf" if жирный else "C:/Windows/Fonts/arial.ttf"
    try:
        return ImageFont.truetype(имя, размер)
    except Exception:
        return ImageFont.load_default()


def main():
    картинка = Image.new("RGB", (ШИРИНА, ВЫСОТА), "white")
    d = ImageDraw.Draw(картинка)
    заголовок = шрифт(22, True)
    подпись_бокса = шрифт(20, True)
    подпись = шрифт(17)

    название = "UML-диаграмма последовательности взаимодействия клиента и сервера (TCP)"
    d.text(((ШИРИНА - d.textlength(название, font=заголовок)) / 2, 25), название, fill="black", font=заголовок)

    x_клиент, x_сервер = 320, 980
    верх, низ = 100, 970
    for x, имя in ((x_клиент, "Клиент"), (x_сервер, "Сервер")):
        d.rectangle([x - 100, верх, x + 100, верх + 50], outline="black", width=2)
        d.text((x - d.textlength(имя, font=подпись_бокса) / 2, верх + 13), имя, fill="black", font=подпись_бокса)
        y = верх + 60
        while y < низ:
            d.line([(x, y), (x, y + 10)], fill="black", width=2)
            y += 18

    шаги = [
        ("server", "self", "socket() — создание сокета"),
        ("server", "self", "bind(127.0.0.1, 8888) — привязка к адресу и порту"),
        ("server", "self", "listen() — прослушивание подключений"),
        ("client", "self", "socket() — создание сокета"),
        ("client", "server", "connect() — подключение (TCP: SYN, SYN-ACK, ACK)"),
        ("server", "self", "accept() — принятие подключения клиента"),
        ("client", "server", "sendall() — сообщение «Привет, сервер!..»"),
        ("server", "self", "recv() — получение сообщения"),
        ("server", "client", "sendall() — ответ «Сервер получил ваше сообщение...»"),
        ("client", "self", "recv() — получение ответа"),
        ("client", "self", "close() — закрытие сокета"),
        ("server", "self", "close() — закрытие соединения и сокета"),
    ]

    y = 205
    for откуда, куда, текст in шаги:
        x1 = x_клиент if откуда == "client" else x_сервер
        if куда == "self":
            if откуда == "client":
                d.line([(x1, y), (x1 + 45, y), (x1 + 45, y + 18), (x1, y + 18)], fill="black", width=2)
                d.polygon([(x1, y + 18), (x1 + 10, y + 13), (x1 + 10, y + 23)], fill="black")
                d.text((x1 + 58, y), текст, fill="black", font=подпись)
            else:
                d.line([(x1, y), (x1 - 45, y), (x1 - 45, y + 18), (x1, y + 18)], fill="black", width=2)
                d.polygon([(x1, y + 18), (x1 - 10, y + 13), (x1 - 10, y + 23)], fill="black")
                d.text((x1 - 58 - d.textlength(текст, font=подпись), y), текст, fill="black", font=подпись)
        else:
            x2 = x_сервер if куда == "server" else x_клиент
            d.line([(x1, y + 9), (x2, y + 9)], fill="black", width=2)
            if x2 > x1:
                d.polygon([(x2, y + 9), (x2 - 10, y + 4), (x2 - 10, y + 14)], fill="black")
            else:
                d.polygon([(x2, y + 9), (x2 + 10, y + 4), (x2 + 10, y + 14)], fill="black")
            d.text(((x1 + x2 - d.textlength(текст, font=подпись)) / 2, y - 22), текст, fill="black", font=подпись)
        y += 62

    путь = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uml_diagram.png")
    картинка.save(путь)
    print(f"UML-диаграмма сохранена: {путь}")


if __name__ == "__main__":
    main()
