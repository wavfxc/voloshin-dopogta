# -*- coding: utf-8 -*-
'''
Multicast-сервер: отправляет периодические сообщения в заданную группу.
Язык программы — русский.
'''

import socket
import struct
import time

# Настройки multicast-группы
ГРУППА = '224.1.1.1'
ПОРТ = 5007
ИНТЕРВАЛ = 2


def main():
    # Создание UDP-сокета для multicast-рассылки
    сервер = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    сервер.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, struct.pack('b', 1))
    print('Multicast-сервер запущен.')
    print(f'Группа: {ГРУППА}, порт: {ПОРТ}')
    print(f'Сообщения отправляются каждые {ИНТЕРВАЛ} с.')
    номер = 1
    while True:
        сообщение = f'Сервер обновлен: сообщение №{номер}'
        сервер.sendto(сообщение.encode('utf-8'), (ГРУППА, ПОРТ))
        print(f'Отправлено в группу: {сообщение}')
        номер += 1
        time.sleep(ИНТЕРВАЛ)


if __name__ == '__main__':
    main()
