from typing_extensions import override

from .monero_output import MoneroOutput
from .monero_key_image import MoneroKeyImage


class MoneroOutputWallet(MoneroOutput):
    """Models a Monero output with wallet extensions."""

    account_index: int | None
    """The index of the account that owns this output."""
    is_frozen: bool | None
    """Indicates if the output is frozen (`True`) or not (`False`)."""
    is_spent: bool | None
    """Indicates if the output is spent (`True`) or not (`False`)."""
    subaddress_index: int | None
    """The index of the subaddress that owns this output."""

    @override
    @staticmethod
    def deserialize(json: str) -> MoneroOutputWallet:
        """
        Deserialize a MoneroOutputWallet from a JSON string.

        :param str json: MoneroOutputWallet in JSON format.
        :returns MoneroOutputWallet: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(
        self, *,
        key_image: MoneroKeyImage | None = None,
        amount: int | None = None,
        index: int | None = None,
        stealth_public_key: str | None = None,
        mask: str | None = None,
        ring_output_indices: list[int] | None = None,
        account_index: int | None = None,
        subaddress_index: int | None = None,
        is_spent: bool | None = None,
        is_frozen: bool | None = None
    ) -> None:
        """
        Initialize a Monero output wallet. The attributes that are not given keep the values of an empty one.

        :param MoneroKeyImage|None key_image: the key image of the output.
        :param int|None amount: output amount in atomic-units.
        :param int|None index: output index.
        :param str|None stealth_public_key: the public key of the output.
        :param str|None mask: the output commitment mask (pseudo-out blinding factor) as a hex string.
        :param list[int]|None ring_output_indices: indices of ring outputs.
        :param int|None account_index: the index of the account that owns this output.
        :param int|None subaddress_index: the index of the subaddress that owns this output.
        :param bool|None is_spent: indicates if the output is spent (`True`) or not (`False`).
        :param bool|None is_frozen: indicates if the output is frozen (`True`) or not (`False`).
        """
        ...

    @override
    def copy(self) -> MoneroOutputWallet:
        """
        Copy current output wallet.

        :returns MoneroOutputWallet: output wallet copy.
        """
        ...

    def merge(self, other: MoneroOutputWallet) -> None: # type: ignore[override]
        """
        Merge current output wallet with another one.

        :param MoneroOutputWallet other: other output wallet to merge with.
        :raises MoneroError: if the two objects disagree on a value that must be the same, for instance two transactions with different hashes.
        """
        ...

    def __lt__(self, other: MoneroOutputWallet) -> bool:
        """
        Compare this output to another by ascending tx height, then account
        index, subaddress index, output index and key image hex (see
        `OutputComparator`).

        :param MoneroOutputWallet other: output to compare against.

        :returns bool: `True` if this output sorts before `other`.
        :raises MoneroError: if an output has no tx to compare by height, or the indices or the key image that the comparison needs.
        """
        ...
