from aiogram.fsm.state import State, StatesGroup


class ShellState(StatesGroup):
    running = State()
