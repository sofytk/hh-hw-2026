from __future__ import annotations

from dataclasses import dataclass

from app.users import User, LocalUser, ForeignUser


LOCAL_PHONE_PREFIX = "+7"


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

    def register_call(self, raw_call: str) -> ActiveCall:
        '''
        Метод принимает только 1 строку и возвращать класс ActiveCall.
        На входе подаётся строка вида "caller_id,caller_name,caller_phone,reciever_id,reciever_name,reciever_phone"

        Например: "1001,Иван Петров,+71234567890,1085,Адам Яковлев,+71255556666"
        '''
        parts = raw_call.split(',')
        if len(parts) != 6:
            raise ValueError("Invalid raw_call format")
        caller_id = int(parts[0])
        caller_name = parts[1]
        caller_phone = parts[2]
        receiver_id = int(parts[3])
        receiver_name = parts[4]
        receiver_phone = parts[5]
        
        if caller_phone.startswith(LOCAL_PHONE_PREFIX):
            caller = LocalUser(caller_id, caller_name, caller_phone)
        else:
            caller = ForeignUser(caller_id, caller_name, caller_phone)
        
        if receiver_phone.startswith(LOCAL_PHONE_PREFIX):
            receiver = LocalUser(receiver_id, receiver_name, receiver_phone)
        else:
            receiver = ForeignUser(receiver_id, receiver_name, receiver_phone)
        
        active_call = ActiveCall(caller, receiver)
        self._active_calls.append(active_call)
        self._active_calls_count += 1
        if active_call.is_cross_border:
            self._cross_border_calls_count += 1
        return active_call

    def get_active_calls_count(self) -> int:
        return self._active_calls_count

    def get_cross_border_calls_count(self) -> int:
        return self._cross_border_calls_count
