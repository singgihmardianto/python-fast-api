import re


def camel_to_snake(name: str) -> str:
    s1 = re.sub(r"(.)([A-Z][a-z]+)", r"\1_\2", name)
    return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", s1).lower()


class _EventBus:
    def __init__(self):
        self._events = []
        self._listeners = []

    def on(self, eventName, callback):
        self._events.append({"eventName": eventName, "callback": callback})

    def triggerOnCreate(self, instance, db, newData):
        self.__trigger(
            eventName=f"created_{camel_to_snake(instance.__name__.removesuffix('Service'))}",
            db=db,
            newData=newData,
        )

    def triggerOnUpdate(self, instance, db, newData):
        self.__trigger(
            eventName=f"update_{camel_to_snake(instance.__name__.removesuffix('Service'))}",
            db=db,
            newData=newData,
        )

    def __trigger(self, eventName, db, **args):
        for event in self._events:
            _eventName, _callback = event["eventName"], event["callback"]
            if _eventName == eventName:
                _callback(db, args)


EventBus = _EventBus()
