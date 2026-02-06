from ..db import SessionLocal
from ..models import User
from bot.use_cases.daily_stats import get_or_create_today_stats

async def check_progress_use_case(telegram_id: int) -> dict:
    async with SessionLocal() as session:
        user = await session.get(User, telegram_id)
        if not user:
            return {}

    stats = await get_or_create_today_stats(telegram_id)

    return {
        "water_logged": stats.water_logged,
        "water_goal": user.water_goal,
        "calories_logged": stats.calories_logged,
        "calorie_goal": user.calorie_goal,
        "calories_burned": stats.calories_burned,
    }
