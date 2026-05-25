import vk_api
from vk_api.longpoll import VkLongPoll, VkEventType
from vk_api.keyboard import VkKeyboard, VkKeyboardColor
import json
import os

from functions import FUNCTIONS, compute_chain
from vba_builder import build_vba

TOKEN = "vk1.a.woimj2vS3elxczfv7YjfH9JKYjXN3Knaa6gvHZ-ccr3rp1mvR11CrL_ecPkE5suLGUgXVBnEXZC2HSLjbzRKYwmQLrfW6caobzuVVwRsyLTU0eHDJ6vJPFIuYBc4zGMMSSy7wjaxYgcSeo329koGEnwiHyhRMe08QM0-SDYoi1dErwsQMJ3UzWOJjQmcMO2s-B4Ch2KlXkh7fuqxjtRqNw"  # получить в настройках сообщества ВК

# Простое хранилище состояний пользователей {user_id: {...}}
STATE = {}

def new_state():
    return {"step": "menu", "chain": []}   # chain: [F3, F2, F1]

def get_state(uid):
    return STATE.setdefault(uid, new_state())

# ---------- Клавиатуры ----------

def main_keyboard():
    kb = VkKeyboard(one_time=False, inline=False)
    kb.add_button("Собрать композицию", color=VkKeyboardColor.PRIMARY)
    kb.add_line()
    kb.add_button("Вычислить", color=VkKeyboardColor.POSITIVE)
    kb.add_button("VBA-код", color=VkKeyboardColor.SECONDARY)
    kb.add_line()
    kb.add_button("Сброс", color=VkKeyboardColor.NEGATIVE)
    return kb

def chain_keyboard(with_back=True):
    """Кнопки выбора очередной функции."""
    kb = VkKeyboard(one_time=False)
    kb.add_button("√x", color=VkKeyboardColor.PRIMARY)
    kb.add_button("1/x", color=VkKeyboardColor.PRIMARY)
    kb.add_button("e^x", color=VkKeyboardColor.PRIMARY)
    if with_back:
        kb.add_line()
        kb.add_button("⬅ Назад", color=VkKeyboardColor.SECONDARY)
    return kb

LABEL_TO_KEY = {"√x": "sqrt", "1/x": "inv", "e^x": "exp"}

def chain_preview(chain):
    if not chain:
        return "пусто"
    # chain: [F3, F2, F1] → отображаем F1(F2(F3(x)))
    s = "x"
    for k in chain:
        s = f"{FUNCTIONS[k]['label']}({s})"
    return s

def prompt_text(st):
    pos = len(st["chain"]) + 1   # 1..3
    if pos > 3:
        return (f"Композиция собрана: y = {chain_preview(st['chain'])}\n"
                "Нажмите «Вычислить» или «VBA-код».")
    labels = {1: "F3 (внутренняя)", 2: "F2 (средняя)", 3: "F1 (внешняя)"}
    return (f"Текущая композиция: y = {chain_preview(st['chain'])}\n"
            f"Выберите {labels[pos]}:")

# ---------- VK ----------

vk_session = vk_api.VkApi(token=TOKEN)
longpoll = VkLongPoll(vk_session)
vk = vk_session.get_api()

def send(uid, text, keyboard=None):
    params = {
        "user_id": uid,
        "message": text,
        "random_id": 0,
    }
    if keyboard:
        params["keyboard"] = keyboard.get_keyboard()
    vk.messages.send(**params)

def send_document(uid, text, filename="Compute.bas"):
    """Отправляет VBA-код файлом."""
    # Получаем сервер для загрузки документов в ЛС
    upload_url = vk.docs.getMessagesUploadServer(peer_id=uid, type="doc")["upload_url"]
    # Загружаем
    import requests
    resp = requests.post(upload_url, files={"file": (filename, text.encode("utf-8"))})
    file_data = resp.json()["file"]
    # Сохраняем
    doc = vk.docs.save(file=file_data, title=filename)["doc"]
    attachment = f"doc{doc['owner_id']}_{doc['id']}"
    vk.messages.send(user_id=uid, message="Готовый VBA-модуль:", attachment=attachment, random_id=0)

# Обработчик

for event in longpoll.listen():
    if event.type != VkEventType.MESSAGE_NEW or not event.to_me:
        continue

    uid = event.user_id
    text = event.text.strip()
    st = get_state(uid)

    # главное меню
    if text in ("Начать", "start", "Сброс"):
        STATE[uid] = new_state()
        send(uid,
             "Моделируем y = F1(F2(F3(x))), где Fi ∈ {√x, 1/x, eˣ}.\n\n"
             "Нажмите «Собрать композицию», чтобы начать.",
             main_keyboard())
        continue

    if text == "Собрать композицию":
        st["step"] = "choosing"
        st["chain"] = []
        send(uid, prompt_text(st), chain_keyboard())
        continue

    if text == "Назад" and st["step"] == "choosing":
        if st["chain"]:
            st["chain"].pop()
            send(uid, prompt_text(st), chain_keyboard())
        else:
            st["step"] = "menu"
            send(uid, "Возврат в главное меню.", main_keyboard())
        continue

    # выбор функций
    if st["step"] == "choosing" and text in LABEL_TO_KEY:
        st["chain"].append(LABEL_TO_KEY[text])
        if len(st["chain"]) == 3:
            st["step"] = "ready"
            send(uid, prompt_text(st), main_keyboard())
        else:
            send(uid, prompt_text(st), chain_keyboard())
        continue

    if text == "Вычислить":
        if st["step"] != "ready":
            send(uid, "Сначала соберите композицию (кнопка «Собрать композицию»).")
            continue
        st["step"] = "await_x"
        send(uid, f"Введите значение x для y = {chain_preview(st['chain'])}:")
        continue

    if st["step"] == "await_x":
        try:
            x = float(text.replace(",", "."))
        except ValueError:
            send(uid, "Введите число, например: 2.5")
            continue
        ok, val, _ = compute_chain(x, st["chain"])
        if not ok:
            send(uid, f"Значение вне области определения:\n{val}")
        else:
            send(uid, f"y = {val}")
        st["step"] = "ready"
        continue

    # vba
    if text == "VBA-код":
        if st["step"] != "ready":
            send(uid, "Сначала соберите композицию.")
            continue
        code = build_vba(st["chain"])
        preview = f"y = {chain_preview(st['chain'])}\n\n```vb\n" + \
                  "\n".join(code.splitlines()[:12]) + "\n... (полный код во вложении)"
        send(uid, preview)
        try:
            send_document(uid, code)
        except Exception as e:
            send(uid, "Полный VBA-код:\n\n" + code)
        continue
# fallback
    send(uid, "Используйте кнопки меню.", main_keyboard())