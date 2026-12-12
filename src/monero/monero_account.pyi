from .serializable_struct import SerializableStruct
from .monero_subaddress import MoneroSubaddress


class MoneroAccount(SerializableStruct):
    """Models a Monero account."""

    balance: int | None
    """The account balance."""
    index: int | None
    """The account index."""
    primary_address: str | None
    """The account primary address."""
    subaddresses: list[MoneroSubaddress]
    """List of account subaddresses."""
    tag: str | None
    """The account tag."""
    unlocked_balance: int | None
    """The account unlocked balance."""

    @staticmethod
    def deserialize(json: str) -> MoneroAccount:
        """
        Deserialize a MoneroAccount from a JSON string.

        :param str json: MoneroAccount in JSON format.
        :returns MoneroAccount: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(
        self, *,
        index: int | None = None,
        primary_address: str | None = None,
        balance: int | None = None,
        unlocked_balance: int | None = None,
        tag: str | None = None,
        subaddresses: list[MoneroSubaddress] | None = None
    ) -> None:
        """
        Initialize a Monero account. The attributes that are not given keep the values of an empty one.

        :param int|None index: the account index.
        :param str|None primary_address: the account primary address.
        :param int|None balance: the account balance.
        :param int|None unlocked_balance: the account unlocked balance.
        :param str|None tag: the account tag.
        :param list[MoneroSubaddress]|None subaddresses: list of account subaddresses.
        """
        ...
