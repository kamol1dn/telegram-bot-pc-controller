from aiogram.fsm.state import State, StatesGroup


class MonitorState(StatesGroup):
    """FSM states for the live monitor."""
    live = State()        # Normal live monitoring (30s)
    wake_locked = State() # Extended monitoring (2h)
