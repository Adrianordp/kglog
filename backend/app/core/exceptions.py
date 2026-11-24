class UserNotFoundException(Exception):
    def __init__(self, detail: str):
        super().__init__(detail)


class CannotChangeUserIdException(Exception):
    def __init__(self, detail: str):
        super().__init__(detail)


class CannotSetUserIdException(Exception):
    def __init__(self, detail: str):
        super().__init__(detail)
