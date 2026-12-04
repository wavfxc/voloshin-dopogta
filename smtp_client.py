# -*- coding: utf-8 -*-
'''
Скрипт отправки письма по протоколу SMTP с вложением.
Письмо содержит: обычный текст, HTML-версию и прикреплённый файл.
Язык программы — русский.
'''

import os
import smtplib
import mimetypes
from email.message import EmailMessage

# Настройки SMTP-сервера (по умолчанию — локальный тестовый сервер,
# для настоящего сервера значения задаются переменными окружения)
SMTP_СЕРВЕР = os.environ.get('SMTP_HOST', '127.0.0.1')
SMTP_ПОРТ = int(os.environ.get('SMTP_PORT', '1025'))
ЛОГИН = os.environ.get('SMTP_USER', '')
ПАРОЛЬ = os.environ.get('SMTP_PASSWORD', '')
ИСПОЛЬЗОВАТЬ_TLS = os.environ.get('SMTP_TLS', '0') == '1'

ОТПРАВИТЕЛЬ = os.environ.get('SMTP_FROM', 'student@example.com')
ПОЛУЧАТЕЛЬ = os.environ.get('SMTP_TO', 'teacher@example.com')

ПАПКА = os.path.dirname(os.path.abspath(__file__))
ФАЙЛ_ВЛОЖЕНИЯ = os.path.join(ПАПКА, 'вложение.txt')


def создать_письмо():
    письмо = EmailMessage()
    письмо['Subject'] = 'Задание №7. Работа с SMTP'
    письмо['From'] = ОТПРАВИТЕЛЬ
    письмо['To'] = ПОЛУЧАТЕЛЬ

    # 1. Текстовая часть письма
    текст = (
        'Здравствуйте!\n\n'
        'Это тестовое письмо, отправленное скриптом на Python по протоколу SMTP.\n'
        'К письму прикреплён текстовый файл.\n\n'
        'С уважением, студент.'
    )
    письмо.set_content(текст)

    # 2. HTML-версия письма
    html = '''<!DOCTYPE html>
<html lang="ru">
<body>
<h2>Здравствуйте!</h2>
<p>Это <b>тестовое письмо</b>, отправленное скриптом на Python по протоколу <i>SMTP</i>.</p>
<p>К письму прикреплён текстовый файл.</p>
<p>С уважением, студент.</p>
</body>
</html>'''
    письмо.add_alternative(html, subtype='html')

    # 3. Вложение — файл
    with open(ФАЙЛ_ВЛОЖЕНИЯ, 'rb') as файл:
        данные = файл.read()
    тип, _ = mimetypes.guess_type(ФАЙЛ_ВЛОЖЕНИЯ)
    основной_тип, подтип = (тип or 'application/octet-stream').split('/', 1)
    письмо.add_attachment(
        данные,
        maintype=основной_тип,
        subtype=подтип,
        filename=os.path.basename(ФАЙЛ_ВЛОЖЕНИЯ),
    )
    return письмо


def main():
    письмо = создать_письмо()
    print('Письмо сформировано:')
    print(f'  Тема: {письмо["Subject"]}')
    print(f'  Отправитель: {письмо["From"]}')
    print(f'  Получатель: {письмо["To"]}')
    print('  Части письма:')
    for часть in письмо.walk():
        if часть.is_multipart():
            continue
        имя = часть.get_filename()
        описание = f'вложение «{имя}»' if имя else 'тело письма'
        print(f'    - {часть.get_content_type()} ({описание})')

    # 4. Подключение к SMTP-серверу
    print(f'Подключение к SMTP-серверу {SMTP_СЕРВЕР}:{SMTP_ПОРТ}...')
    with smtplib.SMTP(SMTP_СЕРВЕР, SMTP_ПОРТ, timeout=15) as smtp:
        код, ответ = smtp.ehlo()
        print(f'Подключение установлено. Ответ сервера на EHLO: {код}')

        # 5. Шифрование и авторизация (для настоящих почтовых серверов)
        if ИСПОЛЬЗОВАТЬ_TLS:
            smtp.starttls()
            smtp.ehlo()
            print('Включено шифрование TLS (STARTTLS).')
        if ЛОГИН:
            smtp.login(ЛОГИН, ПАРОЛЬ)
            print('Авторизация на сервере выполнена.')

        # 6. Отправка письма (команды MAIL FROM, RCPT TO, DATA)
        print('Отправка письма...')
        smtp.send_message(письмо)
        print('Письмо успешно отправлено.')

    # 7. Завершение сеанса (команда QUIT)
    print('Соединение с SMTP-сервером закрыто. Работа скрипта завершена.')


if __name__ == '__main__':
    main()
