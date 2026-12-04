import utils.tezos as tezos


def test_uri_to_cid_accepts_ipfs_prefixes():
    assert tezos._uri_to_cid("ipfs://QmHash") == "QmHash"
    assert tezos._uri_to_cid("ipfs://bafyHash") == "bafyHash"
    assert tezos._uri_to_cid("ipfs://zdj7Hash") == "zdj7Hash"


def test_uri_to_cid_ignores_non_ipfs_values():
    assert tezos._uri_to_cid("https://example.com/file.png") is None
    assert tezos._uri_to_cid("") is None
    assert tezos._uri_to_cid(None) is None


def test_extract_token_data_reads_artifact_and_metadata_cids(monkeypatch):
    monkeypatch.setattr(
        tezos,
        "_get_artifact_metadata",
        lambda artifact_uri: "ipfs://bafkreiMetadata",
    )
    token = {"id": 7, "metadata": {"artifactUri": "ipfs://QmArtifact"}}

    token_id, artifact_cid, metadata_cid = tezos.extract_token_data(token)

    assert token_id == 7
    assert artifact_cid == "QmArtifact"
    assert metadata_cid == "bafkreiMetadata"


def test_extract_token_data_without_metadata(monkeypatch):
    monkeypatch.setattr(tezos, "_get_artifact_metadata", lambda artifact_uri: None)

    token_id, artifact_cid, metadata_cid = tezos.extract_token_data({"id": 8})

    assert token_id == 8
    assert artifact_cid is None
    assert metadata_cid is None
