from .serializable_struct import SerializableStruct
from .monero_key_image import MoneroKeyImage
from .monero_tx import MoneroTx


class MoneroOutput(SerializableStruct):
    """Models a Monero transaction output."""

    amount: int | None
    """Output amount in atomic-units."""
    index: int | None
    """Output index."""
    key_image: MoneroKeyImage | None
    """The key image of the output."""
    mask: str | None
    """The output commitment mask (pseudo-out blinding factor) as a hex string."""
    ring_output_indices: list[int]
    """Indices of ring outputs."""
    stealth_public_key: str | None
    """The public key of the output."""
    tx: MoneroTx | None
    """The transaction related to this output."""

    @property
    def is_locked(self) -> bool | None:
        """Indicates if the tx of this output is locked (`True`) or not (`False`), `None` if it is unknown."""
        ...

    @staticmethod
    def deserialize(json: str) -> MoneroOutput:
        """
        Deserialize a MoneroOutput from a JSON string.

        :param str json: MoneroOutput in JSON format.
        :returns MoneroOutput: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(self, *, key_image: MoneroKeyImage | None = None, amount: int | None = None, index: int | None = None, stealth_public_key: str | None = None, mask: str | None = None, ring_output_indices: list[int] | None = None) -> None:
        """
        Initialize a Monero output. The attributes that are not given keep the values of an empty one.

        :param MoneroKeyImage|None key_image: the key image of the output.
        :param int|None amount: output amount in atomic-units.
        :param int|None index: output index.
        :param str|None stealth_public_key: the public key of the output.
        :param str|None mask: the output commitment mask (pseudo-out blinding factor) as a hex string.
        :param list[int]|None ring_output_indices: indices of ring outputs.
        """
        ...

    def copy(self) -> MoneroOutput:
        """
        Copy current output.

        :returns MoneroOutput: output copy.
        """
        ...

    def merge(self, other: MoneroOutput) -> None:
        """
        Merge current output wallet with another output.

        :param MoneroOutput other: other output to merge with.
        :raises MoneroError: if the two objects disagree on a value that must be the same, for instance two transactions with different hashes.
        """
        ...
