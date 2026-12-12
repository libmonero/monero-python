from .serializable_struct import SerializableStruct


class SslOptions(SerializableStruct):
    """Models SSL options for a Monero rpc connection."""

    ssl_private_key_path: str | None
    """Path to private ssl key."""
    ssl_certificate_path: str | None
    """Path to private ssl certificate."""
    ssl_ca_file: str | None
    """Path to ssl CA file."""
    ssl_allowed_fingerprints: list[str]
    """Allowed ssl fingerprints."""
    ssl_allow_any_cert: bool | None
    """Allow any certificate."""

    @staticmethod
    def deserialize(json: str) -> SslOptions:
        """
        Deserialize an SslOptions from a JSON string.

        :param str json: SslOptions in JSON format.
        :returns SslOptions: deserialized instance.
        :raises MoneroError: if `json` is not valid JSON. JSON of another shape is not checked.
        """
        ...

    def __init__(self, *, ssl_private_key_path: str | None = None, ssl_certificate_path: str | None = None, ssl_ca_file: str | None = None, ssl_allowed_fingerprints: list[str] | None = None, ssl_allow_any_cert: bool | None = None) -> None:
        """
        Initialize a SSL options. The attributes that are not given keep the values of an empty one.

        :param str|None ssl_private_key_path: path to private ssl key.
        :param str|None ssl_certificate_path: path to private ssl certificate.
        :param str|None ssl_ca_file: path to ssl CA file.
        :param list[str]|None ssl_allowed_fingerprints: allowed ssl fingerprints.
        :param bool|None ssl_allow_any_cert: allow any certificate.
        """
        ...
