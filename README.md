# Задание № 5. Реализация Multicast-приложения

Multicast-сервер, который отправляет периодические сообщения в заданную группу, и Multicast-клиенты, подписанные на группу. Язык программирования — Python, модуль `socket`. Программа, вывод консоли и отчёт — на русском языке.

## Состав ветки

- `multicast_server.py` — Multicast-сервер: каждые 2 секунды отправляет сообщение «Сервер обновлен: сообщение №N» в группу 224.1.1.1, порт 5007.
- `multicast_client.py` — Multicast-клиент: подписывается на группу 224.1.1.1 через IP_ADD_MEMBERSHIP и принимает сообщения.
- `Отчет_Задание_5_Multicast.docx` — отчёт: описание работы, код, скриншоты CMD.
- `multicast_server_cmd.png` — скриншот работы Multicast-сервера в CMD.
- `multicast_client1_cmd.png` — скриншот работы первого Multicast-клиента в CMD.
- `multicast_client2_cmd.png` — скриншот работы второго Multicast-клиента в CMD.

## Как запустить

1. В первом окне CMD: `python multicast_server.py`
2. Во втором окне CMD: `python multicast_client.py`
3. В третьем окне CMD: `python multicast_client.py`

Оба клиента, подписанные на группу 224.1.1.1, получают одни и те же сообщения одновременно.

## Работа сервера

![Multicast-сервер в CMD](multicast_server_cmd.png)

## Работа первого клиента

![Первый Multicast-клиент в CMD](multicast_client1_cmd.png)

## Работа второго клиента

![Второй Multicast-клиент в CMD](multicast_client2_cmd.png)
