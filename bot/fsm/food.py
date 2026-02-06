from aiogram.fsm.state import State, StatesGroup

class FoodStates(StatesGroup):
    product = State()
    grams = State()
