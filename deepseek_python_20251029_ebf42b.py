# Проверяем наличие глаголов действий
action_verbs = ["запусти", "открой", "включи", "найди", "скажи", "сверни", "закрой", "заверши", "выключи"]
has_action = any(verb in command for verb in action_verbs)

if not has_action:
    self.log_message("Команда не содержит глагола действия")
    return