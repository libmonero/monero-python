import inspect
import logging
import pytest

from typing import Any

import monero
from monero import MoneroKeyImage
from utils import BaseTestClass

logger: logging.Logger = logging.getLogger("TestContainers")

# the exported classes that are containers, which can be built without arguments
CONTAINERS: list[tuple[str, type]] = sorted(
    (name, cls) for name, cls in vars(monero).items()
    if inspect.isclass(cls) and hasattr(cls, "__len__") and hasattr(cls, "__getitem__") and not issubclass(cls, BaseException)
)


@pytest.mark.unit
class TestContainers(BaseTestClass):
    """Unit tests of the containers that the module exports."""

    # Can use every container that the module exports: they used to be built, and then to call themselves until the process died
    @pytest.mark.parametrize("name, cls", CONTAINERS, ids=[name for name, _ in CONTAINERS])
    def test_container_is_usable(self, name: str, cls: type) -> None:
        container: Any = cls()
        assert len(container) == 0
        assert list(container) == []
        assert not container
        assert repr(container) is not None
        assert container.copy() is not container if hasattr(container, "copy") else True
        container.clear()
        assert len(container) == 0

    # Can list the containers that are checked, so that one that is exported and not usable is not missed for being left out
    def test_containers_are_listed(self) -> None:
        names: list[str] = [name for name, _ in CONTAINERS]
        logger.debug(f"containers: {names}")
        assert "VectorMoneroTx" in names and "VectorString" in names

    # Can leave out the vector of key images and the map of uint64, which python gets as a list and a dict
    def test_key_images_and_uint64_map_are_not_exported(self) -> None:
        assert not hasattr(monero, "VectorKeyImagePtr")
        assert not hasattr(monero, "UInt64Map")

    # Can get the key images as a list
    def test_key_images_are_a_list(self) -> None:
        key_images: Any = MoneroKeyImage.deserialize_key_images('{"keyImages": [{"hex": "ab", "signature": "cd"}]}')
        assert isinstance(key_images, list)
        assert [key_image.hex for key_image in key_images] == ["ab"] # type: ignore
