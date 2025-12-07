import enum


class Generic_Visibility(enum.Enum):
    VISIBLE = "visible"
    INVISIBLE = "invisible"


class Generic_Status(enum.Enum):
    PENDING = "pending"
    PAID = "paid"
    

class Generic_Delivery_Status(enum.Enum):
    PENDING = "pending"
    SENT = "sent"
    RECEIVED = "received"
