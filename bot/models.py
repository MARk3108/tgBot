from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from datetime import date

class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    telegram_id: Mapped[int] = mapped_column(primary_key=True)
    weight: Mapped[int]
    height: Mapped[int]
    age: Mapped[int]
    activity: Mapped[int]
    city: Mapped[str]
    calorie_goal: Mapped[int]
    water_goal: Mapped[int]


class DailyStats(Base):
    __tablename__ = "daily_stats"

    id: Mapped[int] = mapped_column(primary_key=True)
    telegram_id: Mapped[int]
    day: Mapped[date]

    water_logged: Mapped[int] = mapped_column(default=0)
    calories_logged: Mapped[int] = mapped_column(default=0)
    calories_burned: Mapped[int] = mapped_column(default=0)
