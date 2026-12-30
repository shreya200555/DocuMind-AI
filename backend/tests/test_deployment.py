from pathlib import Path

import yaml


def test_docker_compose_defines_application_stack():
    repository = Path(__file__).resolve().parents[2]
    compose = yaml.safe_load((repository / "docker-compose.yml").read_text())

    assert set(compose["services"]) == {"postgres", "backend", "frontend"}
    assert {"postgres_data", "document_data"} <= set(compose["volumes"])
    assert (repository / "Dockerfile.backend").exists()
    assert (repository / "Dockerfile.frontend").exists()
