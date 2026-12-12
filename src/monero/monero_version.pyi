from .serializable_struct import SerializableStruct


class MoneroVersion(SerializableStruct):
    """Models a Monero version."""

    is_release: bool | None
    """States if the monero software version corresponds to an official tagged release (`True`), or not (`False`)."""
    number: int | None
    """Number of the monero software version."""

    @staticmethod
    def deserialize(json: str) -> MoneroVersion:
        """
        Deserialize a MoneroVersion from a JSON string.

        :param str json: MoneroVersion in JSON format.
        :returns MoneroVersion: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(self, *, number: int | None = None, is_release: bool | None = None) -> None:
        """
        Initialize a Monero version. The attributes that are not given keep the values of an empty one.

        :param int|None number: number of the monero software version.
        :param bool|None is_release: states if the monero software version corresponds to an official tagged release (`True`), or not (`False`).
        """
        ...
