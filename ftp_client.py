# -*- coding: utf-8 -*-
'''
FTP-клиент: подключается к публичному FTP-серверу,
авторизуется и скачивает текстовый файл.
Язык программы — русский.
'''

import os
from ftplib import FTP

# Настройки публичного FTP-сервера (тестовый сервер Rebex),
# при необходимости значения задаются переменными окружения
FTP_СЕРВЕР = os.environ.get('FTP_HOST', 'test.rebex.net')
FTP_ПОРТ = int(os.environ.get('FTP_PORT', '21'))
ЛОГИН = os.environ.get('FTP_USER', 'demo')
ПАРОЛЬ = os.environ.get('FTP_PASSWORD', 'password')
УДАЛЁННЫЙ_ФАЙЛ = os.environ.get('FTP_FILE', 'readme.txt')

ПАПКА = os.path.dirname(os.path.abspath(__file__))
ЛОКАЛЬНЫЙ_ФАЙЛ = os.path.join(ПАПКА, 'скачанный_' + os.path.basename(УДАЛЁННЫЙ_ФАЙЛ))


def main():
    # 1. Подключение к FTP-серверу (управляющее соединение, порт 21)
    print(f'Подключение к FTP-серверу {FTP_СЕРВЕР}:{FTP_ПОРТ}...')
    ftp = FTP(timeout=20)
    ftp.encoding = 'utf-8'
    приветствие = ftp.connect(FTP_СЕРВЕР, FTP_ПОРТ)
    print('Подключение установлено. Приветствие сервера:')
    for строка in приветствие.splitlines():
        print(f'  {строка}')

    # 2. Авторизация (команды USER и PASS)
    print(f'Авторизация под пользователем «{ЛОГИН}»...')
    ответ = ftp.login(ЛОГИН, ПАРОЛЬ)
    print(f'Ответ сервера: {ответ}')
    print(f'Текущий каталог на сервере: {ftp.pwd()}')

    # 3. Список файлов в каталоге (команда NLST)
    print('Файлы в каталоге:')
    for имя in ftp.nlst():
        print(f'  - {имя}')

    # 4. Размер файла (SIZE) и скачивание в двоичном режиме (TYPE I, RETR)
    ftp.voidcmd('TYPE I')
    размер = ftp.size(УДАЛЁННЫЙ_ФАЙЛ)
    print(f'Размер файла «{УДАЛЁННЫЙ_ФАЙЛ}» на сервере: {размер} байт')
    print(f'Скачивание файла «{УДАЛЁННЫЙ_ФАЙЛ}»...')
    with open(ЛОКАЛЬНЫЙ_ФАЙЛ, 'wb') as файл:
        ответ = ftp.retrbinary(f'RETR {УДАЛЁННЫЙ_ФАЙЛ}', файл.write)
    print(f'Ответ сервера: {ответ}')
    print(f'Файл сохранён: {os.path.basename(ЛОКАЛЬНЫЙ_ФАЙЛ)} ({os.path.getsize(ЛОКАЛЬНЫЙ_ФАЙЛ)} байт)')

    # 5. Вывод содержимого скачанного текстового файла
    print()
    print('--- Содержимое скачанного файла ---')
    with open(ЛОКАЛЬНЫЙ_ФАЙЛ, encoding='utf-8', errors='replace') as файл:
        print(файл.read().rstrip())
    print('--- Конец файла ---')
    print()

    # 6. Завершение сеанса (команда QUIT)
    ftp.quit()
    print('Соединение с FTP-сервером закрыто. Работа клиента завершена.')


if __name__ == '__main__':
    main()
