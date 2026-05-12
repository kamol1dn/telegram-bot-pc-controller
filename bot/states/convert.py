from aiogram.fsm.state import State, StatesGroup


class ConvertState(StatesGroup):
    waiting_file = State()
    picking_format = State()
    converting = State()
