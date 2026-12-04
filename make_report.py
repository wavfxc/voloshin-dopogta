# -*- coding: utf-8 -*-
"""Сборка Word-отчёта по заданию №1. Введение в сети."""
import os
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

BASE = os.path.dirname(os.path.abspath(__file__))

doc = Document()
style = doc.styles["Normal"]
style.font.name = "Times New Roman"
style.font.size = Pt(12)

t = doc.add_heading("Отчёт по заданию № 1", level=0)
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
p = doc.add_paragraph("Введение в сети. Анализ и проектирование")
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph("Тема: клиент-серверное приложение на TCP-сокетах. Язык программирования — Python, модуль socket. Программа, вывод консоли и отчёт — на русском языке.")

doc.add_heading("1. Цель работы", level=1)
doc.add_paragraph("Изучить методы API сокетов, перечислить компоненты, необходимые для построения клиент-серверного приложения, составить UML-диаграмму взаимодействия клиента и сервера по протоколу TCP, разработать работающие сервер и клиент и проверить их обмен сообщениями.")

doc.add_heading("2. Методы API сокетов (Python, модуль socket)", level=1)
doc.add_paragraph("В Python работа с сетью выполняется через встроенный модуль socket. Сокет создаётся вызовом socket.socket(), где первый аргумент — семейство адресов (AF_INET — IPv4), второй — тип сокета (SOCK_STREAM — надёжный потоковый протокол TCP). Все данные передаются в виде байтов, поэтому строки перед отправкой кодируются в UTF-8 (encode), а после получения — декодируются (decode).")

rows_data = [
    ("Создание сокета", "socket(AF_INET, SOCK_STREAM)", "Создание TCP-сокета для IPv4"),
    ("Серверная часть", "bind((адрес, порт)), listen(), accept()", "Привязка к адресу 127.0.0.1 и порту 8888, прослушивание подключений, принятие подключения клиента"),
    ("Клиентская часть", "connect((адрес, порт))", "Подключение к серверу 127.0.0.1:8888"),
    ("Обмен данными", "sendall(), recv(1024)", "Отправка сообщения серверу и получение ответа; recv(1024) — чтение до 1024 байт"),
    ("Завершение работы", "close()", "Закрытие соединения и сокета на обеих сторонах"),
]
table = doc.add_table(rows=1, cols=3)
table.style = "Table Grid"
hdr = table.rows[0].cells
hdr[0].text = "Компонент"
hdr[1].text = "Методы API"
hdr[2].text = "Назначение"
for comp, methods, purpose in rows_data:
    cells = table.add_row().cells
    cells[0].text = comp
    cells[1].text = methods
    cells[2].text = purpose

doc.add_heading("3. Описание программы", level=1)
doc.add_paragraph("Программа состоит из двух файлов: server.py (сервер) и client.py (клиент). Сервер запускается первым: создаёт сокет, привязывается к адресу 127.0.0.1 и порту 8888, переходит в режим прослушивания и ждёт клиента. Клиент создаёт сокет и подключается к серверу, отправляет сообщение «Привет, сервер! Это сообщение от клиента.», получает ответ «Сервер получил ваше сообщение: …» и закрывает соединение. Сервер после отправки ответа также закрывает соединение и завершает работу.")

def add_code(heading, filename):
    doc.add_heading(heading, level=1)
    path = os.path.join(BASE, filename)
    with open(path, encoding="utf-8") as f:
        code = f.read()
    for line in code.splitlines():
        par = doc.add_paragraph()
        par.paragraph_format.space_after = Pt(1)
        par.paragraph_format.space_before = Pt(0)
        run = par.add_run(line if line else " ")
        run.font.name = "Consolas"
        run.font.size = Pt(9)

add_code("4. Код сервера (server.py)", "server.py")
add_code("5. Код клиента (client.py)", "client.py")

doc.add_heading("6. UML-диаграмма взаимодействия клиента и сервера (TCP)", level=1)
doc.add_paragraph("Диаграмма последовательности показывает порядок вызовов: сервер создаёт сокет, привязывается к адресу и порту и слушает подключения; клиент создаёт сокет и подключается (TCP: SYN, SYN-ACK, ACK); сервер принимает подключение; клиент отправляет сообщение, сервер принимает его и отправляет ответ; обе стороны закрывают сокеты.")
doc.add_picture(os.path.join(BASE, "uml_diagram.png"), width=Inches(6.2))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
cap = doc.add_paragraph("Рисунок 1 — UML-диаграмма последовательности взаимодействия клиента и сервера (TCP)")
cap.alignment = WD_ALIGN_PARAGRAPH.CENTER

doc.add_heading("7. Запуск и проверка работы", level=1)
doc.add_paragraph("Сервер и клиент запускались в отдельных окнах CMD. Клиент успешно подключился к серверу 127.0.0.1:8888, отправил сообщение, сервер принял его и отправил ответ, после чего обе стороны корректно закрыли соединение.")
doc.add_picture(os.path.join(BASE, "server_cmd.png"), width=Inches(6.2))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
cap = doc.add_paragraph("Рисунок 2 — Работа сервера в CMD")
cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
doc.add_picture(os.path.join(BASE, "client_cmd.png"), width=Inches(6.2))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
cap = doc.add_paragraph("Рисунок 3 — Работа клиента в CMD")
cap.alignment = WD_ALIGN_PARAGRAPH.CENTER

doc.add_heading("8. Вывод", level=1)
doc.add_paragraph("Методы API сокетов изучены, компоненты клиент-серверного приложения перечислены, UML-диаграмма составлена. Разработанные на Python сервер и клиент успешно обмениваются сообщениями по протоколу TCP: подключение устанавливается, сообщение доставляется, ответ возвращается, соединения закрываются без ошибок.")

output = os.path.join(BASE, "Отчет_Задание_1_Введение_в_сети.docx")
doc.save(output)
print(f"Отчёт сохранён: {output}")
