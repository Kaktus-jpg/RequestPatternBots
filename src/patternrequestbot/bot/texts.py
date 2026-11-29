main_menu_text = (
    "Здравствуйте! Вам чем-нибудь помочь? Оставьте заявку кнопкой или командой /request.\n"
    "Ответы анкеты будут отправлены администратору."
)

get_name_text = "Как к вам обращаться?"

get_contact_text = "Как с вами связаться? Напишите телефон, почту или @username."

get_message_text = "Кратко опишите, чем вам помочь."

request_accept_text = (
    "Спасибо, {name}! Ваша заявка #{request_id} принята:\n\n"
    "👤 Имя: {name}\n"
    "📲 Контакт: {contact}\n"
    "💬 Сообщение к заказу: {message}"
)

request_btn_text = "Оставить заявку ✏"

back_main_btn_text = "В главное меню ↩️"

##################### Standard edit

cancel_text = "Отмена: /cancel."

skip_text = "Чтобы пропустить: /skip."


questionnaire_is_field_text = (
    "Анкета заполнена\n\nПовторить отправку: /retry\nОтменить: /cancel"
)

questionnaire_is_canceled_text = "Анкета отменена"

no_active_questionnaire_text = "Нет активной анкеты"

questionnaire_send_error_text = (
    "Не получилось подтвердить доставку. Ответы сохранены.\n\n"
    "Попробуйте позже: /retry\n"
    "Отмена: /cancel"
)

questionnaire_key_error_text = (
    "Ошибка: элемент заявки не был найден\n\nПопробуйте позже: /retry\nОтмена: /cancel"
)

pending_msg_text = "Повторить отправку: /retry\nОтменить: /cancel"

no_active_request_to_retry_text = "Нет заполненной заявки для повторной отправки."

write_msg_text = "Нужен текст от 1 до {limit} символов.\n\n{text}"

cmd_start_description = "Приветствие"

cmd_request_description = "Оставить заявку"

cmd_cancel_description = "Отменить анкету"

cmd_retry_description = "Повторить отправку"
