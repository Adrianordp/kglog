class UserNotFoundException(Exception):
    def __init__(self, detail: str):
        super().__init__(detail)


class CannotChangeIdException(Exception):
    def __init__(self, detail: str):
        super().__init__(detail)


class CannotSetIdException(Exception):
    def __init__(self, detail: str):
        super().__init__(detail)


class BodyMeasurementsNotFoundException(Exception):
    def __init__(self, detail: str):
        super().__init__(detail)


class BodyCompositionNotFoundException(Exception):
    def __init__(self, detail: str):
        super().__init__(detail)
