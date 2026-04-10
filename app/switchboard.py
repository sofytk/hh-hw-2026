from __future__ import annotations

from dataclasses import dataclass

from app.users import User, LocalUser, ForeignUser

import re


LOCAL_PHONE_PREFIX = "+7"
''' регулярка для валидации номера телефона. Cмотрим, 
чтобы телефон начинался с "+", содержал только цифры и имел длину 10-15 символов'''
PHONE_PATTERN = re.compile(r"^\+\d{10,15}$") 

@dataclass(slots=True)
class ActiveCall:
    caller: User
    receiver: User

    @property
    def is_cross_border(self) -> bool:
        return type(self.caller) is not type(self.receiver)


class Switchboard:
    def __init__(self) -> None:
        self._active_calls: list[ActiveCall] = []
        self._active_calls_count = 0
        self._cross_border_calls_count = 0

    def _normalize_name(self, name: str) -> str:
        '''метод нормализует ФИО, приводя к стандартному виду, если ФИО приходит, например в формате ИвАНОВ ИваН'''
        return " ".join(word.capitalize() for word in name.strip().split())
    
    def _validate_and_parse(self, raw_call: str) -> tuple:
        ''' валидируем данные '''

        if not raw_call or not isinstance(raw_call, str):
            raise ValueError("raw_call must be a non-empty string")

        parts = raw_call.split(',')
        if len(parts) != 6:
            raise ValueError("Invalid raw_call format")

        caller_id_str, caller_name, caller_phone, receiver_id_str, receiver_name, receiver_phone = parts

        if not caller_id_str.isdigit() or not receiver_id_str.isdigit():
            raise ValueError("IDs must be integers")

        caller_id = int(caller_id_str)
        receiver_id = int(receiver_id_str)

        if not caller_name.strip() or not receiver_name.strip():
            raise ValueError("Names must be non-empty")

        caller_name = self._normalize_name(caller_name)
        receiver_name = self._normalize_name(receiver_name)

        for phone in (caller_phone, receiver_phone):
            if not PHONE_PATTERN.match(phone):
                raise ValueError(f"Invalid phone format: {phone}")

        return (
            caller_id, caller_name, caller_phone,
            receiver_id, receiver_name, receiver_phone
        )
    
    def _create_user(self, user_id: int, name: str, phone: str) -> User:
        ''' создаём нового пользователя '''
        if phone.startswith(LOCAL_PHONE_PREFIX):
            return LocalUser(user_id, name, phone)
        return ForeignUser(user_id, name, phone)
    
    def register_call(self, raw_call: str) -> ActiveCall:
        '''
        Метод принимает только 1 строку и возвращать класс ActiveCall.
        На входе подаётся строка вида "caller_id,caller_name,caller_phone,reciever_id,reciever_name,reciever_phone"

        Например: "1001,Иван Петров,+71234567890,1085,Адам Яковлев,+71255556666"
        '''
        (caller_id, caller_name, caller_phone, receiver_id, receiver_name, receiver_phone) = self._validate_and_parse(raw_call)

        caller = self._create_user(caller_id, caller_name, caller_phone)
        receiver = self._create_user(receiver_id, receiver_name, receiver_phone)

        active_call = ActiveCall(caller, receiver)
        self._active_calls.append(active_call)

        if active_call.is_cross_border:
            self._cross_border_calls_count += 1

        return active_call

    def get_active_calls_count(self) -> int:
        return len(self._active_calls)

    def get_cross_border_calls_count(self) -> int:
        return self._cross_border_calls_count


    