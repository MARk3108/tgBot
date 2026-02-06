from aiogram.fsm.context import FSMContext
from ..fsm.profile import ProfileStates
from ..models import User
from ..db import SessionLocal
from ..services.calculate_norms import calculate_calorie_norm, calculate_water_norm
from ..services.weather import get_temperature

class SetProfileUseCase:

    steps = ["weight", "height", "age", "activity", "city"]

    async def save_all(
        self, telegram_id: int, weight: int, height: int,
        age: int, activity: int, city: str
    ) -> str:
        temp = get_temperature(city)
        if temp is None:
            temp = 20
        calorie_goal = calculate_calorie_norm(weight, height, age, activity)
        water_goal = calculate_water_norm(weight, activity, temp)

        async with SessionLocal() as session:
            user = await session.get(User, telegram_id)
            if not user:
                user = User(
                    telegram_id=telegram_id,
                    weight=weight,
                    height=height,
                    age=age,
                    activity=activity,
                    city=city,
                    calorie_goal=calorie_goal,
                    water_goal=water_goal,
                )
                session.add(user)
            else:
                user.weight = weight
                user.height = height
                user.age = age
                user.activity = activity
                user.city = city
                user.calorie_goal = calorie_goal
                user.water_goal = water_goal
            await session.commit()

        return (
            f"Профиль успешно сохранён!\n"
            f"Ваша норма калорий {calorie_goal} в день.\n"
            f"Ваша норма воды {water_goal} мл в день."
        )


    async def step_by_step(
        self, telegram_id: int, message_text: str, state: FSMContext
    ) -> str:
        data = await state.get_data()
        current_step = await state.get_state()

        if current_step is None:
            await state.set_state(ProfileStates.weight)
            return "Введите ваш вес (в кг):"
        
        step_name = current_step.split(":")[-1]

        if step_name in ["weight", "height", "age", "activity"]:
            try:
                value = int(message_text)
                if value <= 0:
                    return "Введите число больше 0!"
                data[step_name] = value
                await state.update_data(data)
            except ValueError:
                return "Введите корректное число!"

        elif step_name == "city":
            data["city"] = message_text
            await state.update_data(data)

            reply = await self.save_all(
                telegram_id,
                data["weight"],
                data["height"],
                data["age"],
                data["activity"],
                data["city"]
            )
            await state.clear()
            return reply

        step_index = self.steps.index(step_name)
        next_step = self.steps[step_index + 1] if step_index + 1 < len(self.steps) else None

        if next_step:
            next_state = getattr(ProfileStates, next_step)
            await state.set_state(next_state)
            prompts = {
                "weight": "Введите ваш вес (в кг):",
                "height": "Введите ваш рост (в см):",
                "age": "Введите ваш возраст:",
                "activity": "Сколько минут активности у вас в день?",
                "city": "В каком городе вы находитесь?"
            }
            return prompts[next_step]

        return "Ошибка: не удалось определить следующий шаг."
