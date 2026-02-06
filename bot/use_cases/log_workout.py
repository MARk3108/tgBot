from aiogram.fsm.context import FSMContext
from bot.fsm.workout import WorkoutStates
from bot.services.calculate_norms import calculate_workout_calories
from bot.use_cases.daily_stats import get_or_create_today_stats
from ..db import SessionLocal

class LogWorkoutUseCase:

    async def log(
        self,
        telegram_id: int,
        workout_type: str | None = None,
        minutes: int | None = None,
        state: FSMContext | None = None
    ) -> str:

        if workout_type is None:
            if state is None:
                return "Ошибка состояния"
            await state.set_state(WorkoutStates.workout_type)
            return "Какой тип тренировки? (бег / ходьба / велосипед)"

        if minutes is None:
            if state is None:
                return "Ошибка состояния"
            await state.update_data(workout_type=workout_type)
            await state.set_state(WorkoutStates.minutes)
            return "Сколько минут длилась тренировка?"

        burned = calculate_workout_calories(workout_type, minutes)
        extra_water = (minutes // 30) * 200

        stats = await get_or_create_today_stats(telegram_id)

        async with SessionLocal() as session:
            stats.calories_burned += burned
            stats.water_logged += extra_water
            session.add(stats)
            await session.commit()

        if state:
            await state.clear()

        return (
            f"Тренировка: {workout_type}\n"
            f"{minutes} минут\n"
            f"Сожжено: {burned} ккал\n"
            f"Дополнительно воды: {extra_water} мл"
        )


log_workout_use_case = LogWorkoutUseCase()
