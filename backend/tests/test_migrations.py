from pathlib import Path

from alembic.config import Config
from alembic.script import ScriptDirectory


def test_migration_revision_chain_has_single_head():
    backend_dir = Path(__file__).resolve().parents[1]
    config = Config(str(backend_dir / "alembic.ini"))
    script = ScriptDirectory.from_config(config)

    heads = script.get_heads()

    assert len(heads) == 1
    assert script.get_revision(heads[0]) is not None
