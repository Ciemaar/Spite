import tempfile
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from spite.analyzer import DirtyAgent
from spite.generator import CleanAgent
from spite.ingest import IngestionManager
from spite.llm import LLMInterface


def test_path_traversal_prevention():
    mock_dirty = MagicMock(spec=DirtyAgent)
    agent = CleanAgent(LLMInterface("fake", "fake"), mock_dirty)
    files = {
        "../../../etc/passwd": "hacked",
        "/absolute/path/test.txt": "hacked again",
        "valid_file.txt": "safe",
    }

    with tempfile.TemporaryDirectory() as tmpdir:
        repo_path = Path(tmpdir)
        agent._write_files(files, repo_path)

        # valid file should be created
        assert (repo_path / "valid_file.txt").exists()

        # traversal and absolute path should not write to those locations
        assert not Path("/absolute/path/test.txt").exists()

        # Ensure it didn't create a literal ../../../etc/passwd folder structure outside
        # The logic prevents `full_path.startswith(repo_path)`
        # so these files should have just been skipped/ignored
        assert (
            len(list(repo_path.glob("**/*"))) == 1
        )  # only valid_file.txt should exist


@pytest.mark.asyncio
async def test_ssrf_prevention():
    manager = IngestionManager()

    # Try to fetch local metadata endpoint
    results = await manager.fetch_urls(["http://169.254.169.254/latest/meta-data"])
    assert len(results) == 0

    # Try local host
    results = await manager.fetch_urls(["http://localhost:8000/admin"])
    assert len(results) == 0

    # Try file protocol
    results = await manager.fetch_urls(["file:///etc/passwd"])
    assert len(results) == 0


@pytest.mark.asyncio
async def test_unresolvable_host_is_not_fetched():
    manager = IngestionManager()
    manager.client = MagicMock()
    manager.client.get = AsyncMock()

    with patch("socket.gethostbyname", side_effect=OSError("no such host")):
        results = await manager.fetch_urls(["http://unresolvable.example/"])

    assert results == {}
    manager.client.get.assert_not_called()
