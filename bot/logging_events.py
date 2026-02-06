import logging

logger = logging.getLogger("bot.events")

def command_received(user_id: int, command: str):
    logger.info(f"Пользователь {user_id} отправил команду {command}")

def food_logged(user_id: int, product: str, grams: int):
    logger.info(f"Пользователь {user_id} добавил блюдо: {product}, {grams} г")

def food_not_found(user_id: int, product: str):
    logger.warning(f"Пользователь {user_id} попытался добавить неизвестное блюдо: {product}")

def food_service_down(user_id: int, product: str):
    logger.error(f"Пользователь {user_id} не смог получить данные о блюде {product} — сервис недоступен")

def water_logged(user_id: int, amount: int):
    logger.info(f"Пользователь {user_id} добавил воду: {amount} мл")

def workout_logged(user_id: int, workout_type: str, minutes: int):
    logger.info(f"Пользователь {user_id} добавил тренировку: {workout_type}, {minutes} мин")

def profile_input(user_id: int, state_name: str, text: str):
    logger.info(f"Пользователь {user_id} ввел данные в состоянии {state_name}: {text}")
