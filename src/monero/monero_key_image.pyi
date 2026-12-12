from .serializable_struct import SerializableStruct


class MoneroKeyImage(SerializableStruct):
    """Models a Monero key image."""

    hex: str | None
    """The key image in hexadecimal format."""
    signature: str | None
    """The key image signature. `None` if not known."""

    @staticmethod
    def deserialize_key_images(key_images_json: str) -> list[MoneroKeyImage]:
        """
        Deserialize key images from a JSON string.

        :param str key_images_json: JSON string with serialized key images.
        :returns list[MoneroKeyImage]: Deserialized key images.
        :raises MoneroError: if `key_images_json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    @staticmethod
    def deserialize(json: str) -> MoneroKeyImage:
        """
        Deserialize a MoneroKeyImage from a JSON string.

        :param str json: MoneroKeyImage in JSON format.
        :returns MoneroKeyImage: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(self, *, hex: str | None = None, signature: str | None = None) -> None:
        """
        Initialize a Monero key image. The attributes that are not given keep the values of an empty one.

        :param str|None hex: the key image in hexadecimal format.
        :param str|None signature: the key image signature. `None` if not known.
        """
        ...

    def copy(self) -> MoneroKeyImage:
        """
        Copy current key image.

        :returns MoneroKeyImage: key image copy.
        """
        ...

    def merge(self, other: MoneroKeyImage) -> None:
        """
        Merge current key image with another one.

        :param MoneroKeyImage other: other key image to merge with.
        :raises MoneroError: if the two objects disagree on a value that must be the same, for instance two transactions with different hashes.
        """
        ...
