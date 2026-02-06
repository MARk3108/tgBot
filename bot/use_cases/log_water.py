from datetime import date
from sqlalchemy import select
from aiogram.fsm.context import FSMContext

from ..db import SessionLocal
from ..models import DailyStats, User
from ..fsm.water import WaterStates


class LogWaterUseCase:

    async def log(
        self,
        telegram_id: int,
        amount: int | None = None,
        state: FSMContext | None = None
    ) -> str:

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
                    water_logged=0
                )
                session.add(stats)
                await session.flush()
            if amount is None:
                if state is None:
                    return "Ошибка состояния"

                await state.set_state(WaterStates.amount)
                return "Сколько воды вы выпили (мл)?"
            if amount <= 0:
                return "Введите число больше 0!"
            stats.water_logged += amount
            await session.commit()

            user = await session.get(User, telegram_id)
            water_goal = user.water_goal if user else 2000

            remaining = water_goal - stats.water_logged

            if remaining <= 0:
                return (
                    f"Выпито: {stats.water_logged} мл\n"
                    f"Вы уже выпили свою норму ({water_goal} мл)"
                )

            return (
                f"Выпито сегодня: {stats.water_logged} мл\n"
                f"Осталось до нормы: {remaining} мл"
            )


log_water_use_case = LogWaterUseCase()
