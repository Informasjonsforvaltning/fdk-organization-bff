"""Unit test cases for adapter module."""

import asyncio
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from fdk_organization_bff.classes import FilterEnum
from fdk_organization_bff.service.adapter import (
    fetch_brreg_data,
    fetch_json_data,
    fetch_json_data_with_post,
    fetch_org_cat_data,
    fetch_org_dataset_catalog_scores,
    fetch_organizations_from_organization_catalog,
    fetch_reference_data,
    query_all_concepts_ordered_by_publisher,
    query_all_dataservices_ordered_by_publisher,
    query_all_datasets_ordered_by_publisher,
    query_all_informationmodels_ordered_by_publisher,
    query_publisher_concepts,
    query_publisher_dataservices,
    query_publisher_datasets,
    query_publisher_informationmodels,
    query_sparql_service,
)


@pytest.mark.unit
@pytest.mark.asyncio
async def test_fetch_json_data_success() -> None:
    """Test fetch_json_data with successful response."""
    mock_response = MagicMock()
    mock_response.status = 200
    mock_response.json = AsyncMock(return_value={"data": "test"})

    mock_session = MagicMock()
    mock_session.get.return_value.__aenter__.return_value = mock_response

    result = await fetch_json_data("http://test.com", None, mock_session)

    assert result == {"data": "test"}
    mock_session.get.assert_called_once()


@pytest.mark.unit
@pytest.mark.asyncio
async def test_fetch_json_data_with_params() -> None:
    """Test fetch_json_data with parameters."""
    mock_response = MagicMock()
    mock_response.status = 200
    mock_response.json = AsyncMock(return_value={"data": "test"})

    mock_session = MagicMock()
    mock_session.get.return_value.__aenter__.return_value = mock_response

    params = {"key": "value"}
    result = await fetch_json_data("http://test.com", params, mock_session)

    assert result == {"data": "test"}
    mock_session.get.assert_called_once()


@pytest.mark.unit
@pytest.mark.asyncio
async def test_fetch_json_data_non_200_status() -> None:
    """Test fetch_json_data with non-200 status."""
    mock_response = MagicMock()
    mock_response.status = 404

    mock_session = MagicMock()
    mock_session.get.return_value.__aenter__.return_value = mock_response

    result = await fetch_json_data("http://test.com", None, mock_session)

    assert result is None


@pytest.mark.unit
@pytest.mark.asyncio
async def test_fetch_json_data_with_post_success() -> None:
    """Test fetch_json_data_with_post with successful response."""
    mock_response = MagicMock()
    mock_response.status = 200
    mock_response.json = AsyncMock(return_value={"data": "test"})

    mock_session = MagicMock()
    mock_session.post.return_value.__aenter__.return_value = mock_response

    data = {"key": "value"}
    result = await fetch_json_data_with_post("http://test.com", data, mock_session)

    assert result == {"data": "test"}
    mock_session.post.assert_called_once_with(
        "http://test.com",
        json=data,
        headers={"Accept": "application/json"},
        timeout=None,
    )


@pytest.mark.unit
@pytest.mark.asyncio
async def test_fetch_json_data_with_post_non_200_status() -> None:
    """Test fetch_json_data_with_post with non-200 status."""
    mock_response = MagicMock()
    mock_response.status = 500

    mock_session = MagicMock()
    mock_session.post.return_value.__aenter__.return_value = mock_response

    data = {"key": "value"}
    result = await fetch_json_data_with_post("http://test.com", data, mock_session)

    assert result is None


@pytest.mark.unit
@pytest.mark.asyncio
async def test_fetch_org_cat_data_success() -> None:
    """Test fetch_org_cat_data with successful response."""
    with patch("fdk_organization_bff.service.adapter.fetch_json_data") as mock_fetch:
        mock_fetch.return_value = {"organizationId": "12345678", "name": "Test Org"}

        mock_session = MagicMock()
        result = await fetch_org_cat_data("12345678", mock_session)

        assert result == {"organizationId": "12345678", "name": "Test Org"}
        mock_fetch.assert_called_once()


@pytest.mark.unit
@pytest.mark.asyncio
async def test_fetch_org_cat_data_none_response() -> None:
    """Test fetch_org_cat_data with None response."""
    with patch("fdk_organization_bff.service.adapter.fetch_json_data") as mock_fetch:
        mock_fetch.return_value = None

        mock_session = MagicMock()
        result = await fetch_org_cat_data("12345678", mock_session)

        assert result == {}


@pytest.mark.unit
@pytest.mark.asyncio
async def test_fetch_org_cat_data_list_response() -> None:
    """Test fetch_org_cat_data with list response (should return empty dict)."""
    with patch("fdk_organization_bff.service.adapter.fetch_json_data") as mock_fetch:
        mock_fetch.return_value = ["item1", "item2"]

        mock_session = MagicMock()
        result = await fetch_org_cat_data("12345678", mock_session)

        assert result == {}


@pytest.mark.unit
@pytest.mark.asyncio
async def test_fetch_organizations_from_organization_catalog_success() -> None:
    """Test fetch_organizations_from_organization_catalog with successful response."""
    with patch("fdk_organization_bff.service.adapter.fetch_json_data") as mock_fetch:
        mock_fetch.return_value = [
            {"organizationId": "12345678", "name": "Org 1"},
            {"organizationId": "87654321", "name": "Org 2"},
        ]

        mock_session = MagicMock()
        result = await fetch_organizations_from_organization_catalog(mock_session, None)

        expected = {
            "12345678": {"organizationId": "12345678", "name": "Org 1"},
            "87654321": {"organizationId": "87654321", "name": "Org 2"},
        }
        assert result == expected


@pytest.mark.unit
@pytest.mark.asyncio
async def test_fetch_organizations_from_organization_catalog_with_org_path() -> None:
    """Test fetch_organizations_from_organization_catalog with org_path parameter."""
    with patch("fdk_organization_bff.service.adapter.fetch_json_data") as mock_fetch:
        mock_fetch.return_value = [{"organizationId": "12345678", "name": "Org 1"}]

        mock_session = MagicMock()
        result = await fetch_organizations_from_organization_catalog(
            mock_session, "/test/path"
        )

        expected = {"12345678": {"organizationId": "12345678", "name": "Org 1"}}
        assert result == expected


@pytest.mark.unit
@pytest.mark.asyncio
async def test_fetch_organizations_from_organization_catalog_none_response() -> None:
    """Test fetch_organizations_from_organization_catalog with None response."""
    with patch("fdk_organization_bff.service.adapter.fetch_json_data") as mock_fetch:
        mock_fetch.return_value = None

        mock_session = MagicMock()
        result = await fetch_organizations_from_organization_catalog(mock_session, None)

        assert result == {}


@pytest.mark.unit
@pytest.mark.asyncio
async def test_fetch_brreg_data_success() -> None:
    """Test fetch_brreg_data with successful response."""
    with patch("fdk_organization_bff.service.adapter.fetch_json_data") as mock_fetch:
        mock_fetch.return_value = {
            "organisasjonsnummer": "12345678",
            "navn": "Test Org",
        }

        mock_session = MagicMock()
        result = await fetch_brreg_data("12345678", mock_session)

        assert result == {"organisasjonsnummer": "12345678", "navn": "Test Org"}


@pytest.mark.unit
@pytest.mark.asyncio
async def test_fetch_brreg_data_none_response() -> None:
    """Test fetch_brreg_data with None response."""
    with patch("fdk_organization_bff.service.adapter.fetch_json_data") as mock_fetch:
        mock_fetch.return_value = None

        mock_session = MagicMock()
        result = await fetch_brreg_data("12345678", mock_session)

        assert result == {}


@pytest.mark.unit
@pytest.mark.asyncio
async def test_fetch_brreg_data_list_response() -> None:
    """Test fetch_brreg_data with list response (should return empty dict)."""
    with patch("fdk_organization_bff.service.adapter.fetch_json_data") as mock_fetch:
        mock_fetch.return_value = ["item1", "item2"]

        mock_session = MagicMock()
        result = await fetch_brreg_data("12345678", mock_session)

        assert result == {}


@pytest.mark.unit
@pytest.mark.asyncio
async def test_fetch_reference_data_success() -> None:
    """Test fetch_reference_data with successful response."""
    with patch("fdk_organization_bff.service.adapter.fetch_json_data") as mock_fetch:
        mock_fetch.return_value = {"data": "reference"}

        mock_session = MagicMock()
        result = await fetch_reference_data("/test/path", mock_session)

        assert result == {"data": "reference"}


@pytest.mark.unit
@pytest.mark.asyncio
async def test_fetch_reference_data_none_response() -> None:
    """Test fetch_reference_data with None response."""
    with patch("fdk_organization_bff.service.adapter.fetch_json_data") as mock_fetch:
        mock_fetch.return_value = None

        mock_session = MagicMock()
        result = await fetch_reference_data("/test/path", mock_session)

        assert result == {}


@pytest.mark.unit
@pytest.mark.asyncio
async def test_fetch_reference_data_list_response() -> None:
    """Test fetch_reference_data with list response (should return empty dict)."""
    with patch("fdk_organization_bff.service.adapter.fetch_json_data") as mock_fetch:
        mock_fetch.return_value = ["item1", "item2"]

        mock_session = MagicMock()
        result = await fetch_reference_data("/test/path", mock_session)

        assert result == {}


@pytest.mark.unit
@pytest.mark.asyncio
async def test_query_sparql_service_success() -> None:
    """Test query_sparql_service with successful response."""
    with patch("fdk_organization_bff.service.adapter.fetch_json_data") as mock_fetch:
        mock_fetch.return_value = {"results": {"bindings": []}}

        mock_session = MagicMock()
        result = await query_sparql_service("SELECT * WHERE { ?s ?p ?o }", mock_session)

        assert result == {"results": {"bindings": []}}


@pytest.mark.unit
@pytest.mark.asyncio
async def test_query_sparql_service_none_response() -> None:
    """Test query_sparql_service with None response."""
    with patch("fdk_organization_bff.service.adapter.fetch_json_data") as mock_fetch:
        mock_fetch.return_value = None

        mock_session = MagicMock()
        result = await query_sparql_service("SELECT * WHERE { ?s ?p ?o }", mock_session)

        assert result == {}


@pytest.mark.unit
@pytest.mark.asyncio
async def test_query_sparql_service_list_response() -> None:
    """Test query_sparql_service with list response (should return empty dict)."""
    with patch("fdk_organization_bff.service.adapter.fetch_json_data") as mock_fetch:
        mock_fetch.return_value = ["item1", "item2"]

        mock_session = MagicMock()
        result = await query_sparql_service("SELECT * WHERE { ?s ?p ?o }", mock_session)

        assert result == {}


ACCESSIBILITY = "https://data.norge.no/vocabulary/dcatno-mqa#accessibility"
FINDABILITY = "https://data.norge.no/vocabulary/dcatno-mqa#findability"


def _aggregate(count: int, accessibility: float, findability: float) -> dict:
    return {
        "count": count,
        "score": accessibility + findability,
        "max_score": 200.0,
        "aggregations": [
            {"id": ACCESSIBILITY, "score": accessibility, "max_score": 100.0},
            {"id": FINDABILITY, "score": findability, "max_score": 100.0},
        ],
    }


@pytest.mark.unit
@pytest.mark.asyncio
async def test_fetch_org_dataset_catalog_scores_success() -> None:
    """Test fetch_org_dataset_catalog_scores with successful response."""
    with patch(
        "fdk_organization_bff.service.adapter.fetch_json_data_with_post"
    ) as mock_fetch:
        mock_fetch.return_value = _aggregate(2, 80.0, 40.0)

        mock_session = MagicMock()
        dataset_uris = ["http://example.com/dataset1", "http://example.com/dataset2"]
        result = await fetch_org_dataset_catalog_scores(dataset_uris, mock_session)

        assert result == {
            "count": 2,
            "aggregations": [
                {"id": ACCESSIBILITY, "score": 80.0, "max_score": 100.0},
                {"id": FINDABILITY, "score": 40.0, "max_score": 100.0},
            ],
        }
        mock_fetch.assert_called_once()
        assert mock_fetch.call_args.args[0].endswith("/api/scores/aggregate")
        assert mock_fetch.call_args.args[1] == {"datasets": dataset_uris}


@pytest.mark.unit
@pytest.mark.asyncio
async def test_fetch_org_dataset_catalog_scores_none_response() -> None:
    """Test fetch_org_dataset_catalog_scores with None response."""
    with patch(
        "fdk_organization_bff.service.adapter.fetch_json_data_with_post"
    ) as mock_fetch:
        mock_fetch.return_value = None

        mock_session = MagicMock()
        dataset_uris = ["http://example.com/dataset1"]
        result = await fetch_org_dataset_catalog_scores(dataset_uris, mock_session)

        assert result == {}


@pytest.mark.unit
@pytest.mark.asyncio
async def test_fetch_org_dataset_catalog_scores_empty_list_makes_no_call() -> None:
    """No request is made when the organization has no datasets."""
    with patch(
        "fdk_organization_bff.service.adapter.fetch_json_data_with_post"
    ) as mock_fetch:
        result = await fetch_org_dataset_catalog_scores([], MagicMock())

        assert result == {}
        mock_fetch.assert_not_called()


@pytest.mark.unit
@pytest.mark.asyncio
async def test_fetch_org_dataset_catalog_scores_deduplicates_uris() -> None:
    """Duplicate dataset URIs are only sent once, preserving order."""
    with patch(
        "fdk_organization_bff.service.adapter.fetch_json_data_with_post"
    ) as mock_fetch:
        mock_fetch.return_value = _aggregate(2, 50.0, 50.0)

        await fetch_org_dataset_catalog_scores(["a", "b", "a", "b"], MagicMock())

        assert mock_fetch.call_args.args[1] == {"datasets": ["a", "b"]}


@pytest.mark.unit
@pytest.mark.asyncio
async def test_fetch_org_dataset_catalog_scores_chunks_large_orgs() -> None:
    """Large orgs are split into chunks and averaged weighted by count."""
    uris = [f"http://example.com/dataset{i}" for i in range(5)]
    responses = {
        # chunk of 2: one scored dataset with full accessibility
        ("http://example.com/dataset0", "http://example.com/dataset1"): _aggregate(
            1, 100.0, 0.0
        ),
        # chunk of 2: two scored datasets with zero accessibility
        ("http://example.com/dataset2", "http://example.com/dataset3"): _aggregate(
            2, 0.0, 30.0
        ),
        # chunk of 1: one scored dataset
        ("http://example.com/dataset4",): _aggregate(1, 0.0, 90.0),
    }

    async def fake_post(
        url: str, data: dict, session: Any, timeout: Any = None
    ) -> dict:
        return responses[tuple(data["datasets"])]

    with patch(
        "fdk_organization_bff.service.adapter.Config.metadata_quality_chunk_size",
        return_value=2,
    ), patch(
        "fdk_organization_bff.service.adapter.fetch_json_data_with_post",
        side_effect=fake_post,
    ) as mock_fetch:
        result = await fetch_org_dataset_catalog_scores(uris, MagicMock())

        assert mock_fetch.call_count == 3
        assert result["count"] == 4
        aggregations = {a["id"]: a for a in result["aggregations"]}
        # accessibility: (100*1 + 0*2 + 0*1) / 4
        assert aggregations[ACCESSIBILITY]["score"] == pytest.approx(25.0)
        # findability: (0*1 + 30*2 + 90*1) / 4
        assert aggregations[FINDABILITY]["score"] == pytest.approx(37.5)
        assert aggregations[ACCESSIBILITY]["max_score"] == pytest.approx(100.0)


@pytest.mark.unit
@pytest.mark.asyncio
async def test_fetch_org_dataset_catalog_scores_ignores_unscored_chunks() -> None:
    """Chunks without any scored datasets do not affect the average."""
    with patch(
        "fdk_organization_bff.service.adapter.Config.metadata_quality_chunk_size",
        return_value=1,
    ), patch(
        "fdk_organization_bff.service.adapter.fetch_json_data_with_post",
        side_effect=[
            _aggregate(1, 60.0, 20.0),
            {"count": 0, "score": 0.0, "max_score": 0.0, "aggregations": []},
        ],
    ):
        result = await fetch_org_dataset_catalog_scores(["a", "b"], MagicMock())

        assert result["count"] == 1
        assert {a["id"]: a["score"] for a in result["aggregations"]} == {
            ACCESSIBILITY: 60.0,
            FINDABILITY: 20.0,
        }


@pytest.mark.unit
@pytest.mark.asyncio
async def test_fetch_org_dataset_catalog_scores_no_scored_datasets() -> None:
    """Empty dict when none of the datasets are scored."""
    with patch(
        "fdk_organization_bff.service.adapter.fetch_json_data_with_post",
        return_value={"count": 0, "score": 0.0, "max_score": 0.0, "aggregations": []},
    ):
        assert await fetch_org_dataset_catalog_scores(["a"], MagicMock()) == {}


@pytest.mark.unit
@pytest.mark.asyncio
async def test_fetch_org_dataset_catalog_scores_failed_chunk() -> None:
    """A single failed chunk gives no score rather than a partial average."""
    with patch(
        "fdk_organization_bff.service.adapter.Config.metadata_quality_chunk_size",
        return_value=1,
    ), patch(
        "fdk_organization_bff.service.adapter.fetch_json_data_with_post",
        side_effect=[_aggregate(1, 60.0, 20.0), None],
    ):
        assert await fetch_org_dataset_catalog_scores(["a", "b"], MagicMock()) == {}


@pytest.mark.unit
@pytest.mark.asyncio
async def test_fetch_org_dataset_catalog_scores_timeout() -> None:
    """Timeouts give no score instead of failing the whole request."""
    with patch(
        "fdk_organization_bff.service.adapter.fetch_json_data_with_post",
        side_effect=asyncio.TimeoutError(),
    ):
        assert await fetch_org_dataset_catalog_scores(["a"], MagicMock()) == {}


@pytest.mark.unit
@pytest.mark.asyncio
async def test_fetch_org_dataset_catalog_scores_bad_data() -> None:
    """Malformed responses give no score."""
    with patch(
        "fdk_organization_bff.service.adapter.fetch_json_data_with_post",
        return_value={"count": 1, "aggregations": [{"id": "x", "score": "str"}]},
    ):
        assert await fetch_org_dataset_catalog_scores(["a"], MagicMock()) == {}


@pytest.mark.unit
@pytest.mark.asyncio
async def test_query_publisher_datasets_success() -> None:
    """Test query_publisher_datasets with successful response."""
    with patch(
        "fdk_organization_bff.service.adapter.query_sparql_service"
    ) as mock_query:
        mock_query.return_value = {
            "results": {
                "bindings": [{"dataset": {"value": "http://example.com/dataset"}}]
            }
        }

        mock_session = MagicMock()
        result = await query_publisher_datasets(
            "12345678", FilterEnum.NONE, mock_session
        )

        assert result == [{"dataset": {"value": "http://example.com/dataset"}}]


@pytest.mark.unit
@pytest.mark.asyncio
async def test_query_publisher_dataservices_success() -> None:
    """Test query_publisher_dataservices with successful response."""
    with patch(
        "fdk_organization_bff.service.adapter.query_sparql_service"
    ) as mock_query:
        mock_query.return_value = {
            "results": {
                "bindings": [{"service": {"value": "http://example.com/service"}}]
            }
        }

        mock_session = MagicMock()
        result = await query_publisher_dataservices(
            "12345678", FilterEnum.NONE, mock_session
        )

        assert result == [{"service": {"value": "http://example.com/service"}}]


@pytest.mark.unit
@pytest.mark.asyncio
async def test_query_publisher_concepts_success() -> None:
    """Test query_publisher_concepts with successful response."""
    with patch(
        "fdk_organization_bff.service.adapter.query_sparql_service"
    ) as mock_query:
        mock_query.return_value = {
            "results": {
                "bindings": [{"concept": {"value": "http://example.com/concept"}}]
            }
        }

        mock_session = MagicMock()
        result = await query_publisher_concepts(
            "12345678", FilterEnum.NONE, mock_session
        )

        assert result == [{"concept": {"value": "http://example.com/concept"}}]


@pytest.mark.unit
@pytest.mark.asyncio
async def test_query_publisher_informationmodels_success() -> None:
    """Test query_publisher_informationmodels with successful response."""
    with patch(
        "fdk_organization_bff.service.adapter.query_sparql_service"
    ) as mock_query:
        mock_query.return_value = {
            "results": {
                "bindings": [
                    {"informationmodel": {"value": "http://example.com/model"}}
                ]
            }
        }

        mock_session = MagicMock()
        result = await query_publisher_informationmodels(
            "12345678", FilterEnum.NONE, mock_session
        )

        assert result == [{"informationmodel": {"value": "http://example.com/model"}}]


@pytest.mark.unit
@pytest.mark.asyncio
async def test_query_all_datasets_ordered_by_publisher_success() -> None:
    """Test query_all_datasets_ordered_by_publisher with successful response."""
    with patch(
        "fdk_organization_bff.service.adapter.query_sparql_service"
    ) as mock_query:
        mock_query.return_value = {
            "results": {
                "bindings": [
                    {
                        "organizationNumber": {"value": "12345678"},
                        "count": {"value": "5"},
                    }
                ]
            }
        }

        mock_session = MagicMock()
        result = await query_all_datasets_ordered_by_publisher(
            FilterEnum.NONE, mock_session
        )

        assert result == [{"org": "12345678", "count": "5"}]


@pytest.mark.unit
@pytest.mark.asyncio
async def test_query_all_dataservices_ordered_by_publisher_success() -> None:
    """Test query_all_dataservices_ordered_by_publisher with successful response."""
    with patch(
        "fdk_organization_bff.service.adapter.query_sparql_service"
    ) as mock_query:
        mock_query.return_value = {
            "results": {
                "bindings": [
                    {
                        "organizationNumber": {"value": "12345678"},
                        "count": {"value": "3"},
                    }
                ]
            }
        }

        mock_session = MagicMock()
        result = await query_all_dataservices_ordered_by_publisher(
            FilterEnum.NONE, mock_session
        )

        assert result == [{"org": "12345678", "count": "3"}]


@pytest.mark.unit
@pytest.mark.asyncio
async def test_query_all_concepts_ordered_by_publisher_success() -> None:
    """Test query_all_concepts_ordered_by_publisher with successful response."""
    with patch(
        "fdk_organization_bff.service.adapter.query_sparql_service"
    ) as mock_query:
        mock_query.return_value = {
            "results": {
                "bindings": [
                    {
                        "organizationNumber": {"value": "12345678"},
                        "count": {"value": "2"},
                    }
                ]
            }
        }

        mock_session = MagicMock()
        result = await query_all_concepts_ordered_by_publisher(
            FilterEnum.NONE, mock_session
        )

        assert result == [{"org": "12345678", "count": "2"}]


@pytest.mark.unit
@pytest.mark.asyncio
async def test_query_all_informationmodels_ordered_by_publisher_success() -> None:
    """Test query_all_informationmodels_ordered_by_publisher with successful response."""
    with patch(
        "fdk_organization_bff.service.adapter.query_sparql_service"
    ) as mock_query:
        mock_query.return_value = {
            "results": {
                "bindings": [
                    {
                        "organizationNumber": {"value": "12345678"},
                        "count": {"value": "1"},
                    }
                ]
            }
        }

        mock_session = MagicMock()
        result = await query_all_informationmodels_ordered_by_publisher(
            FilterEnum.NONE, mock_session
        )

        assert result == [{"org": "12345678", "count": "1"}]
