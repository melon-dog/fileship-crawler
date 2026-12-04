import json

import crawler_state as state


def _use_tmp_storage(monkeypatch, tmp_path):
    monkeypatch.setattr(state, "DATA_DIR", tmp_path)
    monkeypatch.setattr(state, "STATE_FILE", tmp_path / "crawler.json")
    monkeypatch.setattr(state, "ERRORS_FILE", tmp_path / "crawler_errors.json")
    monkeypatch.setattr(state, "IPFS_LOST_FILE", tmp_path / "lost_ipfs_cids.json")


def test_load_defaults(monkeypatch, tmp_path):
    _use_tmp_storage(monkeypatch, tmp_path)

    assert state.load() == (0, 0)


def test_save_and_load(monkeypatch, tmp_path):
    _use_tmp_storage(monkeypatch, tmp_path)

    state.save(123, 45)

    assert state.load() == (123, 45)
    assert json.loads((tmp_path / "crawler.json").read_text()) == {
        "last_id": 123,
        "count": 45,
    }


def test_errors_move_to_lost_after_max_retries(monkeypatch, tmp_path):
    _use_tmp_storage(monkeypatch, tmp_path)
    cid = "bafyexample"

    state.add_error(cid)

    assert state.get_errors() == [cid]
    assert state.get_retry_count(cid) == 1

    for _ in range(state.MAX_RETRIES_PER_CID):
        state.increment_retry(cid)

    assert cid not in state.get_errors()
    assert state.get_lost_ipfs_cids() == [cid]


def test_remove_error(monkeypatch, tmp_path):
    _use_tmp_storage(monkeypatch, tmp_path)

    state.add_error("cid")
    state.remove_error("cid")

    assert state.get_errors() == []
