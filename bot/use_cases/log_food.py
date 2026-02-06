from datetime import date
from sqlalchemy import select
from aiogram.fsm.context import FSMContext

from ..db import SessionLocal
from ..models import DailyStats, User
from ..fsm.food import FoodStates
from ..services.food_api import get_food_calories_per_100g


class LogFoodUseCase:

    async def log(
        self,
        telegram_id: int,
        product: str | None = None,
        grams: int | None = None,
        state: FSMContext | None = None
    ) -> str:

        if product is None:
            if state is None:
                return "Ошибка состояния"
            await state.set_state(FoodStates.product)
            return "Какое блюдо вы съели?"

        if grams is None:
            if state is None:
                return "Ошибка состояния"
            await state.update_data(product=product)
            await state.set_state(FoodStates.grams)
            return "Сколько грамм вы съели?"

        result = get_food_calories_per_100g(product)

        if result == "SERVICE_ERROR":
            if state:
                await state.clear()
            return (
                "Сервис информации о продуктах сейчас недоступен.\n"
            )

        if result == "NOT_FOUND":
            if state:
                await state.clear()
                await state.set_state(FoodStates.product)
            return (
                f"Блюдо «{product}» не найдено.\n"
                "Попробуйте более общее название."
            )

        kcal_100g = result
        calories = int(kcal_100g * grams / 100)

        async with SessionLocal() as session:
            today = date.today()

            stats = await session.scalar(
                select(DailyStats).where(
                    (DailyStats.telegram_id == telegram_id) &
                    (DailyStats.day == today)
                )
            )

            if stats is None:
                stats = DailyStats(
                    telegram_id=telegram_id,
                    day=today,
                    calories_logged=0
                )
                session.add(stats)
                await session.flush()

            stats.calories_logged += calories

            user = await session.get(User, telegram_id)
            calorie_goal = user.calorie_goal if user else 2000

            await session.commit()

        if state:
            await state.clear()

        diff = calorie_goal - stats.calories_logged

        if diff >= 0:
            return (
                f"{product} — {grams} г\n"
                f"{calories} ккал\n\n"
                f"Всего сегодня: {stats.calories_logged} ккал\n"
                f"Осталось до нормы: {diff} ккал"
            )

        return (
            f"{product} — {grams} г\n"
            f"{calories} ккал\n\n"
            f"Всего сегодня: {stats.calories_logged} ккал\n"
            f"Вы превысили норму на {-diff} ккал"
        )


log_food_use_case = LogFoodUseCase()
