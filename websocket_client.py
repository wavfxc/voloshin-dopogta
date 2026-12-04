# -*- coding: utf-8 -*-
'''
WebSocket-клиент полноценного чата на чистом модуле socket.
Рукопожатие и кадры WebSocket реализованы по RFC 6455:
кадры клиента обязательно маскируются.
Язык программы — русский.
'''

import base64
import os
import socket
import struct
import sys
import threading

# Настройки подключения к серверу
АДРЕС_СЕРВЕРА = '127.0.0.1'
ПОРТ_СЕРВЕРА = 9001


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
        заголовок.append(0x80 | len(данные))
    elif len(данные) < 65536:
        заголовок.append(0x80 | 126)
        заголовок += struct.pack('>H', len(данные))
    else:
        заголовок.append(0x80 | 127)
        заголовок += struct.pack('>Q', len(данные))
    маска = os.urandom(4)
    маскированные = bytes(б ^ маска[i % 4] for i, б in enumerate(данные))
    соединение.sendall(bytes(заголовок) + маска + маскированные)


def рукопожатие(соединение):
    ключ = base64.b64encode(os.urandom(16)).decode('utf-8')
    запрос = (
        'GET / HTTP/1.1\r\n'
        f'Host: {АДРЕС_СЕРВЕРА}:{ПОРТ_СЕРВЕРА}\r\n'
        'Upgrade: websocket\r\n'
        'Connection: Upgrade\r\n'
        f'Sec-WebSocket-Key: {ключ}\r\n'
        'Sec-WebSocket-Version: 13\r\n'
        '\r\n'
    )
    соединение.sendall(запрос.encode('utf-8'))
    ответ = b''
    while b'\r\n\r\n' not in ответ:
        часть = соединение.recv(4096)
        if not часть:
            return False
        ответ += часть
    return b'101' in ответ.split(b'\r\n', 1)[0]


def получать_сообщения(соединение):
    while True:
        try:
            код_операции, данные = прочитать_кадр(соединение)
        except OSError:
            break
        if данные is None or код_операции == 8:
            print('Соединение с сервером закрыто.')
            break
        if код_операции == 1:
            print(данные.decode('utf-8', errors='ignore'))


def main():
    # 1. Создание сокета и подключение к серверу
    клиент = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    print(f'Подключение к серверу чата ws://{АДРЕС_СЕРВЕРА}:{ПОРТ_СЕРВЕРА}...')
    клиент.connect((АДРЕС_СЕРВЕРА, ПОРТ_СЕРВЕРА))

    # 2. Рукопожатие WebSocket
    if not рукопожатие(клиент):
        print('Ошибка: сервер не принял рукопожатие WebSocket.')
        клиент.close()
        return
    print('Подключение по WebSocket установлено.')

    # 3. Имя пользователя: аргумент запуска или ввод с клавиатуры
    if len(sys.argv) > 1:
        имя = sys.argv[1]
    else:
        имя = input('Введите ваше имя: ').strip() or 'Без имени'
    отправить_кадр(клиент, имя)

    # 4. Приём сообщений идёт в отдельном потоке
    поток = threading.Thread(target=получать_сообщения, args=(клиент,), daemon=True)
    поток.start()
    print(f'Вы вошли в чат как {имя}. Вводите сообщения, для выхода напишите /выход')

    # 5. Отправка сообщений
    try:
        while True:
            сообщение = input()
            if сообщение.strip().lower() == '/выход':
                break
            if сообщение.strip():
                отправить_кадр(клиент, сообщение)
    except (EOFError, KeyboardInterrupt):
        pass
    finally:
        try:
            клиент.close()
        except OSError:
            pass
    print('Работа клиента завершена.')


if __name__ == '__main__':
    main()
