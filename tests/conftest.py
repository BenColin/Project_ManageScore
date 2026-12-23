import pytest

from managescore import database, passwords

passwords._N = 2**4  # 测试不需要高强度哈希，降低耗时


@pytest.fixture
def conn(tmp_path):
    connection = database.open_database(tmp_path / "data" / "managescore.db")
    yield connection
    connection.close()
