from aiogram.fsm.state import State, StatesGroup


class YtdlpState(StatesGroup):
    waiting_url = State()
    picking_format = State()
    downloading = State()
