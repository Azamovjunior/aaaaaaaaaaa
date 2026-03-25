from aiogram.fsm.state import StatesGroup, State


class RegistrationStates(StatesGroup):
    waiting_name = State()
    waiting_age = State()
    waiting_phone = State()


class AdminChatStates(StatesGroup):
    chatting = State()


class UserChatStates(StatesGroup):
    chatting = State()


class AIChatStates(StatesGroup):
    chatting = State()
