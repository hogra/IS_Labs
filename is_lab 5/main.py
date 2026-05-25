import vk_api
from vk_api.longpoll import VkLongPoll, VkEventType
from vk_api.keyboard import VkKeyboard, VkKeyboardColor
from vk_api.utils import get_random_id
import requests
import xml.etree.ElementTree as ET

# КОНФИГУРАЦИЯ БОТА
VK_TOKEN = "vk1.a.woimj2vS3elxczfv7YjfH9JKYjXN3Knaa6gvHZ-ccr3rp1mvR11CrL_ecPkE5suLGUgXVBnEXZC2HSLjbzRKYwmQLrfW6caobzuVVwRsyLTU0eHDJ6vJPFIuYBc4zGMMSSy7wjaxYgcSeo329koGEnwiHyhRMe08QM0-SDYoi1dErwsQMJ3UzWOJjQmcMO2s-B4Ch2KlXkh7fuqxjtRqNw"

# для выбора
CURRENCIES = {
    "USD": "Доллар США",
    "EUR": "Евро",
    "CNY": "Китайский юань"
}
CBR_URL = "http://www.cbr.ru/scripts/XML_daily.asp"


def get_currency_rate(currency_code):  # Функция для получения курса конкретной валюты по её коду (USD, EUR, CNY)
    try:  # Начало блока обработки исключений для предотвращения вылета программы
        response = requests.get(CBR_URL, timeout=10)  # Отправляем запрос на сервер ЦБ и ждем ответ не более 10 секунд
        response.raise_for_status()  # Проверяем, что запрос прошел успешно (код 200), иначе вызываем ошибку

        root = ET.fromstring(response.content)  # Превращаем текст ответа (XML) в дерево объектов для поиска
        date = root.attrib.get('Date', 'сегодня')  # Извлекаем дату актуальности курсов из атрибута корневого тега

        for valute in root.findall('Valute'):  # Перебираем все элементы с тегом 'Valute' в полученном списке
            char_code = valute.find('CharCode').text  # Считываем текстовый код валюты (например, 'USD')

            if char_code == currency_code:  # Если код в списке совпал с тем, который запросил пользователь
                name = valute.find('Name').text  # Получаем полное название валюты на русском языке
                value = valute.find('Value').text  # Получаем текущее значение курса в рублях
                nominal = valute.find('Nominal').text  # Получаем номинал (за сколько единиц валюты указана цена)

                # Возвращаем сформированную строку с результатом для вывода пользователю
                return f"Курс ЦБ РФ на {date}:\n{nominal} {name} = {value} руб."

        return "⚠Валюта не найдена."  # Возвращаем сообщение, если цикл прошел, но код не совпал

    except Exception as e:  # Если на любом этапе (сеть, парсинг) произошла ошибка
        return f"Ошибка получения данных: {e}"  # Возвращаем описание ошибки пользователю


def create_keyboard():  # Функция для генерации графического меню (клавиатуры) в чате

    keyboard = VkKeyboard(one_time=False)  # Создаем объект клавиатуры, которая не исчезает после нажатия

    keyboard.add_button('Курс USD', color=VkKeyboardColor.PRIMARY)  # Добавляем синюю кнопку для Доллара
    keyboard.add_button('Курс EUR', color=VkKeyboardColor.PRIMARY)  # Добавляем синюю кнопку для Евро
    keyboard.add_line()  # Переходим на новую строку кнопок
    keyboard.add_button('Курс CNY',
                        color=VkKeyboardColor.PRIMARY)  # Добавляем кнопку для Юаня (третья валюта по заданию)

    return keyboard.get_keyboard()  # Возвращаем готовую клавиатуру в формате JSON для API ВК


def main():  # Основная функция управления логикой бота
    try:  # Блок обработки ошибок инициализации
        vk_session = vk_api.VkApi(token=VK_TOKEN)  # Создаем сессию связи с ВК, используя наш токен
        vk = vk_session.get_api()  # Получаем доступ к методам API (отправка сообщений и т.д.)
        longpoll = VkLongPoll(vk_session)  # Инициализируем систему Long Poll для мгновенного получения сообщений
        print("Бот ИС успешно запущен!")  # Выводим сообщение в консоль о старте программы
    except Exception as e:  # Если токен неверен или нет интернета
        print(f"Ошибка запуска: {e}")  # Печатаем ошибку в консоль
        return  # Завершаем выполнение программы

    for event in longpoll.listen():  # Запускаем бесконечный цикл прослушивания новых событий от ВК
        if event.type == VkEventType.MESSAGE_NEW and event.to_me:  # Если пришло новое сообщение именно нам (боту)
            user_id = event.user_id  # Сохраняем ID пользователя, который нам написал
            text = event.text.upper()  # Приводим текст сообщения к верхнему регистру для удобства сравнения

            if "USD" in text:  # Если в тексте сообщения есть упоминание USD
                msg = get_currency_rate("USD")  # Вызываем функцию получения курса доллара
            elif "EUR" in text:  # Если в тексте сообщения есть упоминание EUR
                msg = get_currency_rate("EUR")  # Вызываем функцию получения курса евро
            elif "CNY" in text:  # Если в тексте сообщения есть упоминание CNY
                msg = get_currency_rate("CNY")  # Вызываем функцию получения курса юаня
            else:  # Если пользователь написал что-то другое или только зашел в чат
                msg = "Выберите валюту для просмотра текущего курса ЦБ РФ."  # Приветствие

            vk.messages.send(  # Вызываем метод API для отправки сообщения пользователю
                user_id=user_id,  # Указываем получателя
                message=msg,  # Указываем текст ответа (курс или приветствие)
                random_id=get_random_id(),  # Передаем уникальный ID, чтобы ВК не отправил сообщение дважды
                keyboard=create_keyboard()  # Прикрепляем созданную нами клавиатуру с кнопками
            )


if __name__ == "__main__":  # Проверяем, запущен ли файл напрямую (не импортирован как модуль)
    main()  # Вызываем главную функцию для старта бота