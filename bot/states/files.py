from aiogram.fsm.state import State, StatesGroup


class FileExplorerState(StatesGroup):
    """FSM states for file explorer."""
    browsing = State()      # Navigating directories
    file_action = State()   # Viewing file action menu
    waiting_upload = State() # Waiting for file upload from user
