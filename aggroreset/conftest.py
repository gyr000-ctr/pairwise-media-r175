import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pytest

from aggroreset.core import AggroReset


@pytest.fixture(autouse=True)
def _reset_aggro_singletons():
    """每个用例独立：清空单例缓存与全局仇恨状态。

    用例内部多次以相同 keep_ratio 构造仍得到同一全局实例（状态连续），
    而不同用例之间互不污染。
    """
    AggroReset._instances.clear()
    yield
    AggroReset._instances.clear()
