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
    print(f'Адрес сервера: ws://{АДРЕС}:{ПОРТ}')
    while True:
        соединение, адрес_клиента = сервер.accept()
        поток = threading.Thread(target=обработать_клиента, args=(соединение, адрес_клиента), daemon=True)
        поток.start()


if __name__ == '__main__':
    main()
