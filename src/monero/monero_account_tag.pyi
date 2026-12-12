import typing

from .serializable_struct import SerializableStruct


class MoneroAccountTag(SerializableStruct):
    """Models a Monero account tag."""

    account_indices: list[int]
    """Account indices with this tag."""
    label: str | None
    """The account tag label."""
    tag: str | None
    """The account tag."""

    @staticmethod
    def deserialize(json: str) -> MoneroAccountTag:
        """
        Deserialize a MoneroAccountTag from a JSON string.

        :param str json: MoneroAccountTag in JSON format.
        :returns MoneroAccountTag: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    @typing.overload
    def __init__(self) -> None:
        """
        Initialize a new Monero account tag.
        """
        ...

    @typing.overload
    def __init__(self, tag: str, label: str) -> None:
        """
        Initialize a new Monero account tag.

        :param str tag: Account tag.
        :param str label: Account label.
        """
        ...

    @typing.overload
    def __init__(self, tag: str, label: str, account_indices: list[int]) -> None:
        """
        Initialize a new Monero account tag.

        :param str tag: Account tag.
        :param str label: Account label.
        :param list[int] account_indices: Account indices.
        """
        ...
