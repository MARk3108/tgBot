from datetime import date, timedelta
from sqlalchemy import select, delete

from ..db import SessionLocal
from ..models import DailyStats


RETENTION_DAYS = 14


async def cleanup_old_stats(session) -> None:
    cutoff_date = date.today() - timedelta(days=RETENTION_DAYS)

    stmt = delete(DailyStats).where(
        DailyStats.day < cutoff_date
    )
    await session.execute(stmt)


async def get_or_create_today_stats(telegram_id: int) -> DailyStats:
    async with SessionLocal() as session:
        await cleanup_old_stats(session)

        query = select(DailyStats).where(
            DailyStats.telegram_id == telegram_id,
            DailyStats.day == date.today(),
        )
        result = await session.execute(query)
        stats = result.scalar_one_or_none()

        if not stats:
            stats = DailyStats(
                telegram_id=telegram_id,
                day=date.today(),
                water_logged=0,
                calories_logged=0,
                calories_burned=0,
            )
            session.add(stats)

        await session.commit()
        return stats
