# -*- coding: utf-8 -*-
'''
Multicast-клиент: подписывается на группу и принимает сообщения.
Язык программы — русский.
'''

import socket
import struct

# Настройки multicast-группы — те же, что у сервера
ГРУППА = '224.1.1.1'
ПОРТ = 5007


def main():
    # Создание UDP-сокета для приёма multicast-сообщений
    клиент = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    клиент.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    # Привязка к порту: адрес пустой, чтобы принимать сообщения группы
    клиент.bind(('', ПОРТ))

    # Подписка на multicast-группу (IP_ADD_MEMBERSHIP)
    группа = socket.inet_aton(ГРУППА)
    запрос = struct.pack('4sL', группа, socket.INADDR_ANY)
    клиент.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, запрос)

    print('Multicast-клиент запущен.')
    print(f'Подписка на группу: {ГРУППА}, порт: {ПОРТ}')
    print('Ожидание сообщений от сервера...')
    полученные = set()
    try:
        while True:
            данные, адрес_отправителя = клиент.recvfrom(1024)
            сообщение = данные.decode('utf-8', errors='ignore')
            if сообщение in полученные:
                continue
            полученные.add(сообщение)
            print(f'Получено сообщение: {сообщение}')
    except KeyboardInterrupt:
        print('Работа клиента остановлена.')
    finally:
        клиент.close()
        print('Соединение закрыто. Работа клиента завершена.')


if __name__ == '__main__':
    main()
