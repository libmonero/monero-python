from .serializable_struct import SerializableStruct


class MoneroSubaddress(SerializableStruct):
    """Models a Monero subaddress."""

    account_index: int | None
    """The subaddress account index."""
    address: str | None
    """Public address."""
    balance: int | None
    """The subaddress balance."""
    index: int | None
    """The subaddress index."""
    is_used: bool | None
    """Indicates if subaddress has been used in receiving funds."""
    label: str | None
    """The subaddress label."""
    num_blocks_to_unlock: int | None
    """Number of blocks to unlock received outputs."""
    num_unspent_outputs: int | None
    """The number of unspent outputs in this subaddress."""
    unlocked_balance: int | None
    """The subaddress unlocked balance."""

    @staticmethod
    def deserialize(json: str) -> MoneroSubaddress:
        """
        Deserialize a MoneroSubaddress from a JSON string.

        :param str json: MoneroSubaddress in JSON format.
        :returns MoneroSubaddress: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(self, *, account_index: int | None = None, index: int | None = None, address: str | None = None, label: str | None = None, balance: int | None = None, unlocked_balance: int | None = None, num_unspent_outputs: int | None = None, is_used: bool | None = None, num_blocks_to_unlock: int | None = None) -> None:
        """
        Initialize a Monero subaddress. The attributes that are not given keep the values of an empty one.

        :param int|None account_index: the subaddress account index.
        :param int|None index: the subaddress index.
        :param str|None address: public address.
        :param str|None label: the subaddress label.
        :param int|None balance: the subaddress balance.
        :param int|None unlocked_balance: the subaddress unlocked balance.
        :param int|None num_unspent_outputs: the number of unspent outputs in this subaddress.
        :param bool|None is_used: indicates if subaddress has been used in receiving funds.
        :param int|None num_blocks_to_unlock: number of blocks to unlock received outputs.
        """
        ...
