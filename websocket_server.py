# -*- coding: utf-8 -*-
'''
WebSocket-сервер полноценного чата на чистом модуле socket.
Рукопожатие и кадры WebSocket реализованы по RFC 6455.
Язык программы — русский.
'''

import base64
import hashlib
import socket
import struct
import threading

# Настройки сервера
АДРЕС = '127.0.0.1'
ПОРТ = 9001
ИДЕНТИФИКАТОР_WS = '258EAFA5-E914-47DA-95CA-C5AB0DC85B11'

# Веб-страница чата: отдаётся сервером по адресу http://127.0.0.1:9001/
СТРАНИЦА_ЧАТА = '''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Чат на WebSocket</title>
<style>
* { box-sizing: border-box; }
body { margin: 0; font-family: Arial, sans-serif; background: #eef2f7; color: #1f2937; }
.окно { max-width: 760px; margin: 24px auto; background: #fff; border-radius: 14px; box-shadow: 0 8px 30px rgba(0,0,0,.12); overflow: hidden; }
.шапка { padding: 18px 22px; background: #2563eb; color: #fff; }
.шапка h1 { margin: 0 0 6px; font-size: 24px; }
.шапка p { margin: 0; opacity: .9; }
.панель { display: flex; gap: 10px; padding: 16px 22px; border-bottom: 1px solid #e5e7eb; }
input { flex: 1; padding: 11px 13px; border: 1px solid #cbd5e1; border-radius: 9px; font-size: 16px; }
button { padding: 11px 18px; border: 0; border-radius: 9px; background: #2563eb; color: #fff; font-size: 16px; cursor: pointer; }
button:disabled { background: #94a3b8; cursor: default; }
#статус { padding: 10px 22px 0; color: #64748b; font-size: 14px; }
#сообщения { height: 420px; overflow-y: auto; padding: 16px 22px; display: flex; flex-direction: column; gap: 9px; }
.сообщение { max-width: 78%; padding: 10px 13px; border-radius: 13px; background: #e2e8f0; align-self: flex-start; white-space: pre-wrap; word-break: break-word; }
.сообщение.моё { background: #2563eb; color: #fff; align-self: flex-end; }
.сообщение.системное { background: transparent; color: #64748b; align-self: center; font-size: 14px; text-align: center; }
.отправка { display: flex; gap: 10px; padding: 16px 22px; border-top: 1px solid #e5e7eb; }
</style>
</head>
<body>
<div class="окно">
  <div class="шапка">
    <h1>Чат на WebSocket</h1>
    <p>Задание №9. Сообщения передаются в реальном времени через ws://127.0.0.1:9001</p>
  </div>
  <div class="панель">
    <input id="имя" placeholder="Ваше имя, например Анна" maxlength="40">
    <button id="подключиться">Войти в чат</button>
  </div>
  <div id="статус">Не подключено. Введите имя и нажмите «Войти в чат».</div>
  <div id="сообщения"></div>
  <div class="отправка">
    <input id="текст" placeholder="Напишите сообщение..." disabled>
    <button id="отправить" disabled>Отправить</button>
  </div>
</div>
<script>
let сокет = null;
let моёИмя = "";
const полеИмени = document.getElementById("имя");
const полеТекста = document.getElementById("текст");
const кнопкаВхода = document.getElementById("подключиться");
const кнопкаОтправки = document.getElementById("отправить");
const статус = document.getElementById("статус");
const список = document.getElementById("сообщения");

function добавитьСообщение(текст) {
  const блок = document.createElement("div");
  блок.className = "сообщение";
  if (текст.startsWith("***")) блок.classList.add("системное");
  else if (моёИмя && текст.startsWith(моёИмя + ": ")) блок.classList.add("моё");
  блок.textContent = текст;
  список.appendChild(блок);
  список.scrollTop = список.scrollHeight;
}

function подключиться() {
  моёИмя = полеИмени.value.trim() || "Без имени";
  сокет = new WebSocket("ws://127.0.0.1:9001");
  статус.textContent = "Подключение к серверу...";
  сокет.onopen = function() {
    сокет.send(моёИмя);
    статус.textContent = "Вы вошли в чат как " + моёИмя + ". Откройте эту страницу во второй вкладке под другим именем, чтобы проверить обмен.";
    полеИмени.disabled = true;
    кнопкаВхода.disabled = true;
    полеТекста.disabled = false;
    кнопкаОтправки.disabled = false;
    полеТекста.focus();
  };
  сокет.onmessage = function(событие) { добавитьСообщение(событие.data); };
  сокет.onclose = function() {
    статус.textContent = "Соединение закрыто. Обновите страницу, чтобы подключиться снова.";
    полеТекста.disabled = true;
    кнопкаОтправки.disabled = true;
  };
  сокет.onerror = function() {
    статус.textContent = "Ошибка подключения. Проверьте, что сервер запущен: python websocket_server.py";
  };
}

function отправить() {
  const текст = полеТекста.value.trim();
  if (!текст || !сокет || сокет.readyState !== WebSocket.OPEN) return;
  сокет.send(текст);
  полеТекста.value = "";
  полеТекста.focus();
}

кнопкаВхода.addEventListener("click", подключиться);
кнопкаОтправки.addEventListener("click", отправить);
полеИмени.addEventListener("keydown", function(событие) { if (событие.key === "Enter") подключиться(); });
полеТекста.addEventListener("keydown", function(событие) { if (событие.key === "Enter") отправить(); });
</script>
</body>
</html>'''

клиенты = {}  # сокет -> имя пользователя
блокировка = threading.Lock()


def прочитать_точно(соединение, количество):
    данные = b''
    while len(данные) < количество:
        часть = соединение.recv(количество - len(данные))
        if not часть:
            return None
        данные += часть
    return данные


def прочитать_кадр(соединение):
    заголовок = прочитать_точно(соединение, 2)
    if заголовок is None:
        return None, None
    первый, второй = заголовок
    код_операции = первый & 0x0F
    маскировано = второй & 0x80
    длина = второй & 0x7F
    if длина == 126:
        данные = прочитать_точно(соединение, 2)
        if данные is None:
            return None, None
        длина = struct.unpack('>H', данные)[0]
    elif длина == 127:
        данные = прочитать_точно(соединение, 8)
        if данные is None:
            return None, None
        длина = struct.unpack('>Q', данные)[0]
    маска = прочитать_точно(соединение, 4) if маскировано else None
    полезная_нагрузка = прочитать_точно(соединение, длина) if длина else b''
    if полезная_нагрузка is None:
        return None, None
    if маска:
        полезная_нагрузка = bytes(б ^ маска[i % 4] for i, б in enumerate(полезная_нагрузка))
    return код_операции, полезная_нагрузка


def отправить_кадр(соединение, текст):
    данные = текст.encode('utf-8')
    заголовок = bytearray([0x81])
    if len(данные) < 126:
        заголовок.append(len(данные))
    elif len(данные) < 65536:
        заголовок.append(126)
        заголовок += struct.pack('>H', len(данные))
    else:
        заголовок.append(127)
        заголовок += struct.pack('>Q', len(данные))
    соединение.sendall(bytes(заголовок) + данные)


def разослать_всем(сообщение, кроме=None):
    print(сообщение)
    with блокировка:
        получатели = list(клиенты.keys())
    for получатель in получатели:
        if получатель is кроме:
            continue
        try:
            отправить_кадр(получатель, сообщение)
        except OSError:
            pass


def рукопожатие(соединение):
    запрос = b''
    while b'\r\n\r\n' not in запрос:
        часть = соединение.recv(4096)
        if not часть:
            return False
        запрос += часть
    ключ = None
    for строка in запрос.decode('utf-8', errors='ignore').splitlines():
        if строка.lower().startswith('sec-websocket-key:'):
            ключ = строка.split(':', 1)[1].strip()
    if not ключ:
        # Обычный браузер открыл http://127.0.0.1:9001/ — отдаём страницу чата
        тело = СТРАНИЦА_ЧАТА.encode('utf-8')
        заголовки = (
            'HTTP/1.1 200 OK\r\n'
            'Content-Type: text/html; charset=utf-8\r\n'
            f'Content-Length: {len(тело)}\r\n'
            'Connection: close\r\n'
            '\r\n'
        )
        соединение.sendall(заголовки.encode('utf-8') + тело)
        return False
    подтверждение = base64.b64encode(hashlib.sha1((ключ + ИДЕНТИФИКАТОР_WS).encode('utf-8')).digest()).decode('utf-8')
    ответ = (
        'HTTP/1.1 101 Switching Protocols\r\n'
        'Upgrade: websocket\r\n'
        'Connection: Upgrade\r\n'
        f'Sec-WebSocket-Accept: {подтверждение}\r\n'
        '\r\n'
    )
    соединение.sendall(ответ.encode('utf-8'))
    return True


def обработать_клиента(соединение, адрес_клиента):
    имя = None
    try:
        if not рукопожатие(соединение):
            соединение.close()
            return
        print(f'Клиент подключился по WebSocket: {адрес_клиента}')
        while True:
            код_операции, данные = прочитать_кадр(соединение)
            if данные is None or код_операции == 8:
                break
            if код_операции == 9:
                continue
            if код_операции != 1:
                continue
            сообщение = данные.decode('utf-8', errors='ignore')
            if имя is None:
                имя = сообщение.strip() or 'Без имени'
                with блокировка:
                    клиенты[соединение] = имя
                разослать_всем(f'*** {имя} присоединился к чату ***')
                print(f'Сейчас в чате участников: {len(клиенты)}')
            else:
                разослать_всем(f'{имя}: {сообщение}')
    except OSError:
        pass
    finally:
        with блокировка:
            клиенты.pop(соединение, None)
        try:
            соединение.close()
        except OSError:
            pass
        if имя:
            разослать_всем(f'*** {имя} покинул чат ***')
        print(f'Соединение с клиентом закрыто: {адрес_клиента}')


def main():
    сервер = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    сервер.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    сервер.bind((АДРЕС, ПОРТ))
    сервер.listen(5)
    print('WebSocket-сервер чата запущен и ожидает подключения...')
    print(f'Сайт чата: http://{АДРЕС}:{ПОРТ}/')
    print(f'Адрес WebSocket-сервера: ws://{АДРЕС}:{ПОРТ}')
    while True:
        соединение, адрес_клиента = сервер.accept()
        поток = threading.Thread(target=обработать_клиента, args=(соединение, адрес_клиента), daemon=True)
        поток.start()


if __name__ == '__main__':
    main()
