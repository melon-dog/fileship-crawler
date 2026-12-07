import time
import requests
from typing import Optional, Dict, Any
from .logger import logger

USER_AGENT = "fileship-crawler/1.0"

TZKT_END_POINT = "https://api.tzkt.io/v1"
TZKT_TOKENS_API = TZKT_END_POINT + "/tokens"

OBJKT_END_POINT = "https://data.objkt.com/v3/graphql"
OBJKT_REQUEST_TIMEOUT = 10

TZKT_REQUEST_TIMEOUT = 10
TZKT_BATCH_SIZE = 101
if TZKT_BATCH_SIZE % 2 == 0:
    TZKT_BATCH_SIZE += 1


def _uri_to_cid(uri):
    if uri is None:
        return None

    if uri.startswith(("ipfs://Q", "ipfs://b", "ipfs://z")):
        return uri[7:]  # Remove 'ipfs://'

    return None


def _extract_token_metadata_cid(artifact_uri):
    return _uri_to_cid(_get_artifact_metadata(artifact_uri))


def extract_token_data(token):
    token_id = token.get("id")
    metadata = token.get("metadata") or {}
    artifact_uri = metadata.get("artifactUri", "")

    return (
        token_id,
        _uri_to_cid(artifact_uri),
        _extract_token_metadata_cid(artifact_uri),
    )


def _fetch_tokens(start_id):
    """INTERNAL USE ONLY: Do not call this function directly."""
    params = {
        "sort.asc": "id",
        "id.gt": start_id,
        "metadata.artifactUri.null": "false",
        "limit": TZKT_BATCH_SIZE,
    }

    try:
        response = requests.get(
            TZKT_TOKENS_API, params=params, timeout=TZKT_REQUEST_TIMEOUT
        )
        response.raise_for_status()
        return response.json()
    except Exception:
        logger.warning("No TZKT response.")

    return []


def fetch_tokens(start_id):
    tokens = _fetch_tokens(start_id)
    while not tokens:
        logger.warning("Retrying in 5 seconds...")
        time.sleep(5)
        tokens = _fetch_tokens(start_id)

    return tokens


def _artifact_metadata_query(artifact_uri: str) -> Dict[str, Any]:
    """INTERNAL USE ONLY: Do not call this function directly."""
    return {
        "operationName": "ArtifactMetadata",
        "query": """
            query ArtifactMetadata($artifactUri: String!) {
                token(where: {artifact_uri: {_eq: $artifactUri}}, limit: 1) {
                    metadata
                }
            }
        """,
        "variables": {"artifactUri": artifact_uri},
    }


def _objkt_query(query: Dict[str, Any]) -> Dict[str, Any]:
    """INTERNAL USE ONLY: Do not call this function directly."""
    failure = {"data": None, "ok": False}
    try:
        response = requests.post(
            OBJKT_END_POINT,
            json=query,
            headers={"content-type": "application/json", "user-agent": USER_AGENT},
            timeout=OBJKT_REQUEST_TIMEOUT,
        )

        response.raise_for_status()
        return {"data": response.json()["data"], "ok": True}

    except Exception:
        return failure


def _get_artifact_metadata(artifact_uri: str) -> Optional[Dict[str, Any]]:
    """INTERNAL USE ONLY: Do not call this function directly."""

    if artifact_uri is None:
        return None

    result = _objkt_query(_artifact_metadata_query(artifact_uri))

    if not result["ok"] or not result["data"]:
        return None

    data = result["data"]
    tokens = data.get("token", [])

    if not isinstance(tokens, list) or len(tokens) == 0:
        return None

    return tokens[0].get("metadata")
