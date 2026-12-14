import pytest

from lexicity import cli


@pytest.fixture(scope="module")
def driver():
    """Conexão com o Neo4j do .env, compartilhada pelos testes das fases que leem o grafo."""
    with cli.driver() as d:
        yield d
