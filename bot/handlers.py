from aiogram import Router
from aiogram.filters import Command
from aiogram.filters.state import StateFilter
from aiogram.types import Message
from aiogram.fsm.context import FSMContext

from bot.fsm.profile import ProfileStates
from bot.fsm.water import WaterStates
from bot.fsm.food import FoodStates
from bot.fsm.workout import WorkoutStates

from bot.use_cases.set_profile import SetProfileUseCase
from bot.use_cases.log_water import log_water_use_case
from bot.use_cases.log_food import log_food_use_case
from bot.use_cases.log_workout import log_workout_use_case
from bot.use_cases.check_progress import check_progress_use_case

from bot.logging_events import (
    command_received,
    food_logged,
    food_not_found,
    food_service_down,
    water_logged,
    workout_logged,
    profile_input
)

router = Router()

@router.message(Command("start"))
async def cmd_start(message: Message):
    command_received(message.from_user.id, "/start")
    await message.answer(
        "Привет! Я бот для трекинга активности.\n"
        "Команды:\n"
        "/set_profile — настроить профиль\n"
        "/log_water — добавить воду\n"
        "/log_food — добавить еду\n"
        "/log_workout — добавить тренировку\n"
        "/check_progress — прогресс за день"
    )


@router.message(Command("set_profile"))
async def set_profile_handler(message: Message, state: FSMContext):
    command_received(message.from_user.id, "/set_profile")
    set_profile_use_case = SetProfileUseCase()
    args = message.text.split()
    if len(args) == 6:
        _, weight, height, age, activity, city = args
        reply = await set_profile_use_case.save_all(
            message.from_user.id,
            int(weight),
            int(height),
            int(age),
            int(activity),
            city
        )
        profile_input(message.from_user.id, "all_params", message.text)
    else:
        reply = await set_profile_use_case.step_by_step(
            message.from_user.id,
            message.text if message.text != "/set_profile" else "",
            state
        )
    await message.answer(reply)


@router.message(StateFilter(ProfileStates))
async def profile_fsm_handler(message: Message, state: FSMContext):
    set_profile_use_case = SetProfileUseCase()
    reply = await set_profile_use_case.step_by_step(
        message.from_user.id,
        message.text,
        state
    )
    current_state = await state.get_state()
    profile_input(message.from_user.id, str(current_state), message.text)
    await message.answer(reply)

@router.message(Command("log_water"))
async def log_water_handler(message: Message, state: FSMContext):
    command_received(message.from_user.id, "/log_water")
    args = message.text.split()
    use_case = log_water_use_case

    if len(args) == 2:
        try:
            amount = int(args[1])
            reply = await use_case.log(message.from_user.id, amount)
            water_logged(message.from_user.id, amount)
        except ValueError:
            reply = "Введите корректное число!"
    else:
        reply = await use_case.log(message.from_user.id, state=state)

    await message.answer(reply)


@router.message(WaterStates.amount)
async def water_fsm(message: Message, state: FSMContext):
    use_case = log_water_use_case
    try:
        amount = int(message.text)
        reply = await use_case.log(message.from_user.id, amount)
        water_logged(message.from_user.id, amount)
    except ValueError:
        reply = "Введите число больше 0!"
    await state.clear()
    await message.answer(reply)

@router.message(Command("log_food"))
async def log_food_handler(message: Message, state: FSMContext):
    command_received(message.from_user.id, "/log_food")
    args = message.text.split()

    if len(args) == 3:
        _, product, grams = args
        reply = await log_food_use_case.log(
            message.from_user.id,
            product=product,
            grams=int(grams),
        )
    elif len(args) == 2:
        _, product = args
        reply = await log_food_use_case.log(
            message.from_user.id,
            product=product,
            state=state
        )
    else:
        reply = await log_food_use_case.log(
            message.from_user.id,
            state=state
        )

    if "не найдено" in reply:
        food_not_found(message.from_user.id, args[1] if len(args) > 1 else "unknown")
    elif "сервис" in reply:
        food_service_down(message.from_user.id, args[1] if len(args) > 1 else "unknown")
    else:
        if len(args) >= 3:
            food_logged(message.from_user.id, args[1], int(args[2]))

    await message.answer(reply)


@router.message(StateFilter(FoodStates.product))
async def food_product_handler(message: Message, state: FSMContext):
    reply = await log_food_use_case.log(
        message.from_user.id,
        product=message.text,
        state=state
    )

    if "не найдено" in reply:
        food_not_found(message.from_user.id, message.text)
    elif "сервис" in reply:
        food_service_down(message.from_user.id, message.text)
    else:
        profile_input(message.from_user.id, str(FoodStates.product), message.text)

    await message.answer(reply)


@router.message(StateFilter(FoodStates.grams))
async def food_grams_handler(message: Message, state: FSMContext):
    try:
        grams = int(message.text)
    except ValueError:
        await message.answer("Введите корректное число грамм!")
        return

    data = await state.get_data()
    product = data.get("product")

    reply = await log_food_use_case.log(
        message.from_user.id,
        product=product,
        grams=grams,
        state=state
    )

    food_logged(message.from_user.id, product, grams)
    await message.answer(reply)

@router.message(Command("log_workout"))
async def log_workout_handler(message: Message, state: FSMContext):
    command_received(message.from_user.id, "/log_workout")
    args = message.text.split()

    if len(args) == 3:
        _, workout, minutes = args
        reply = await log_workout_use_case.log(
            message.from_user.id,
            workout_type=workout,
            minutes=int(minutes),
        )
        workout_logged(message.from_user.id, workout, int(minutes))
    elif len(args) == 2:
        _, workout = args
        reply = await log_workout_use_case.log(
            message.from_user.id,
            workout_type=workout,
            state=state
        )
    else:
        reply = await log_workout_use_case.log(
            message.from_user.id,
            state=state
        )

    await message.answer(reply)

@router.message(WorkoutStates.workout_type)
async def workout_type_handler(message: Message, state: FSMContext):
    reply = await log_workout_use_case.log(
        message.from_user.id,
        workout_type=message.text.lower(),
        state=state
    )
    profile_input(message.from_user.id, str(WorkoutStates.workout_type), message.text)
    await message.answer(reply)


@router.message(WorkoutStates.minutes)
async def workout_minutes_handler(message: Message, state: FSMContext):
    try:
        minutes = int(message.text)
        if minutes <= 0:
            raise ValueError
    except ValueError:
        await message.answer("Введите корректное количество минут!")
        return

    data = await state.get_data()
    workout_type = data.get("workout_type")

    reply = await log_workout_use_case.log(
        message.from_user.id,
        workout_type=workout_type,
        minutes=minutes,
        state=state
    )
    workout_logged(message.from_user.id, workout_type, minutes)
    await message.answer(reply)

@router.message(Command("check_progress"))
async def check_progress(message: Message):
    command_received(message.from_user.id, "/check_progress")
    data = await check_progress_use_case(message.from_user.id)

    if not data:
        await message.answer("Сначала настрой профиль: /set_profile")
        return

    balance = data['calories_logged'] - data['calories_burned']

    await message.answer(
        "Прогресс за сегодня:\n\n"
        f"Вода: {data['water_logged']} / {data['water_goal']} мл\n"
        f"Калории употреблено: {data['calories_logged']} ккал\n"
        f"Калории сожжено: {data['calories_burned']} ккал\n"
        f"Баланс: {balance} / {data['calorie_goal']} ккал"
    )
