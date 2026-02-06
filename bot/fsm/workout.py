from aiogram.fsm.state import StatesGroup, State

class WorkoutStates(StatesGroup):
    workout_type = State()
    minutes = State()
