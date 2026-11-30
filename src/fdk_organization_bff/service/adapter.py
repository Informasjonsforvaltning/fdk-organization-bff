"""Adapter layer module for fdk-organization-bff."""

import asyncio
from itertools import batched
import logging
from typing import Dict, List, Optional, Union

from aiohttp import ClientError, ClientSession, ClientTimeout

from fdk_organization_bff.classes import FilterEnum
from fdk_organization_bff.config import Config
from fdk_organization_bff.sparql.concept_queries import (
    build_concepts_by_publisher_query,
    build_org_concepts_query,
    concepts_report_query,
)
from fdk_organization_bff.sparql.dataservice_queries import (
    build_dataservices_by_publisher_query,
    build_org_dataservice_query,
    data_services_report_query,
)
from fdk_organization_bff.sparql.dataset_queries import (
    build_datasets_by_publisher_query,
    build_nap_datasets_by_publisher_query,
    build_nap_org_datasets_query,
    build_org_datasets_query,
    datasets_format_report_query,
    datasets_general_report_query,
    datasets_publisher_report_query,
)
from fdk_organization_bff.sparql.informationmodel_queries import (
    build_informationmodels_by_publisher_query,
    build_org_informationmodels_query,
    info_models_report_query,
)
from fdk_organization_bff.utils.mappers import count_list_from_sparql_response
from fdk_organization_bff.utils.utils import url_with_params


async def fetch_json_data(
    url: str, params: Optional[Dict[str, str]], session: ClientSession
) -> Optional[Union[Dict, List]]:
    """Fetch json data from url."""
    async with session.get(
        url_with_params(url, params), headers={"Accept": "application/json"}
    ) as response:
        return await response.json() if response.status == 200 else None


async def fetch_json_data_with_post(
    url: str,
    data: Dict,
    session: ClientSession,
    timeout: Optional[ClientTimeout] = None,
) -> Optional[Union[Dict, List]]:
    """Fetch json data from url."""
    async with session.post(
        url, json=data, headers={"Accept": "application/json"}, timeout=timeout
    ) as response:
        return await response.json() if response.status == 200 else None


async def fetch_org_cat_data(id: str, session: ClientSession) -> Dict:
    """Fetch organization data from organization-catalog."""
    url = f"{Config.org_cat_uri()}/organizations/{id}"
    org_cat_data = await fetch_json_data(url, None, session)
    if org_cat_data and isinstance(org_cat_data, Dict):
        return org_cat_data
    else:
        return dict()


async def fetch_organizations_from_organization_catalog(
    session: ClientSession, org_path: Optional[str]
) -> Dict:
    """Fetch organizations from organization-catalog."""
    params = {"orgPath": org_path} if org_path else None
    url = f"{Config.org_cat_uri()}/organizations"
    org_list = await fetch_json_data(url, params, session)
    return {org["organizationId"]: org for org in org_list} if org_list else dict()


async def fetch_brreg_data(id: str, session: ClientSession) -> Dict:
    """Fetch organization data from Enhetsregisteret."""
    url = f"{Config.data_brreg_uri()}/enhetsregisteret/api/enheter/{id}"
    brreg_data = await fetch_json_data(url, None, session)
    if brreg_data and isinstance(brreg_data, Dict):
        return brreg_data
    else:
        return dict()


async def fetch_reference_data(path: str, session: ClientSession) -> Dict:
    """Fetch reference data from reference-data."""
    url = f"{Config.reference_data_uri()}/reference-data{path}"
    reference_data = await fetch_json_data(url, None, session)
    if reference_data and isinstance(reference_data, Dict):
        return reference_data
    else:
        return dict()


async def query_sparql_service(query: str, session: ClientSession) -> Dict:
    """Query fdk-sparql-service."""
    url = f"{Config.sparql_uri()}"
    params = {"query": query}
    datasets = await fetch_json_data(url, params, session)
    if datasets and isinstance(datasets, Dict):
        return datasets
    else:
        return dict()


async def query_publisher_datasets(
    id: str, filter: FilterEnum, session: ClientSession
) -> List:
    """Query publisher datasets from fdk-sparql-service."""
    if filter is FilterEnum.NAP:
        query = build_nap_org_datasets_query(id)
    else:
        query = build_org_datasets_query(id)

    response = await query_sparql_service(query, session)
    results = response.get("results")
    org_datasets = results.get("bindings") if results else []
    return org_datasets if org_datasets else []


async def query_publisher_informationmodels(
    id: str, filter: FilterEnum, session: ClientSession
) -> List:
    """Query publisher informationmodels from fdk-sparql-service."""
    if filter is FilterEnum.NAP:
        return list()

    results = (
        await query_sparql_service(build_org_informationmodels_query(id), session)
    ).get("results")
    org_concepts = results.get("bindings") if results else []

    return org_concepts if org_concepts else []


async def query_publisher_concepts(
    id: str, filter: FilterEnum, session: ClientSession
) -> List:
    """Query publisher concepts from fdk-sparql-service."""
    if filter is FilterEnum.NAP:
        return list()

    results = (await query_sparql_service(build_org_concepts_query(id), session)).get(
        "results"
    )
    org_concepts = results.get("bindings") if results else []

    return org_concepts if org_concepts else []


async def query_publisher_dataservices(
    id: str, filter: FilterEnum, session: ClientSession
) -> List:
    """Query publisher dataservices from fdk-sparql-service."""
    if filter is FilterEnum.NAP:
        return list()
    else:
        response = await query_sparql_service(build_org_dataservice_query(id), session)
        results = response.get("results")
        org_dataservices = results.get("bindings") if results else []
        return org_dataservices if org_dataservices else []


async def query_all_dataservices_ordered_by_publisher(
    filter: FilterEnum, session: ClientSession
) -> List:
    """Query all dataservices from fdk-sparql-service and order by publisher."""
    if filter is FilterEnum.NAP:
        return list()
    else:
        response = await query_sparql_service(
            build_dataservices_by_publisher_query(), session
        )
        return count_list_from_sparql_response(response)


async def query_all_concepts_ordered_by_publisher(
    filter: FilterEnum, session: ClientSession
) -> List:
    """Query all dataservices from fdk-sparql-service and order by publisher."""
    if filter is FilterEnum.NAP:
        return list()
    else:
        response = await query_sparql_service(
            build_concepts_by_publisher_query(), session
        )
        return count_list_from_sparql_response(response)


async def query_all_informationmodels_ordered_by_publisher(
    filter: FilterEnum, session: ClientSession
) -> List:
    """Query all dataservices from fdk-sparql-service and order by publisher."""
    if filter is FilterEnum.NAP:
        return list()
    else:
        response = await query_sparql_service(
            build_informationmodels_by_publisher_query(), session
        )
        return count_list_from_sparql_response(response)


async def query_all_datasets_ordered_by_publisher(
    filter: FilterEnum, session: ClientSession
) -> List:
    """Query all datasets from fdk-sparql-service and order by publisher."""
    if filter is FilterEnum.NAP:
        query = build_nap_datasets_by_publisher_query()
    else:
        query = build_datasets_by_publisher_query()

    response = await query_sparql_service(query, session)
    return count_list_from_sparql_response(response)


async def fetch_org_dataset_catalog_scores(
    uris: List[str], session: ClientSession
) -> Dict:
    """Fetch average MQA scores for an organization's datasets."""
    unique_uris = list(dict.fromkeys(uris))
    if not unique_uris:
        return dict()

    url = f"{Config.metadata_uri()}/api/scores/aggregate"
    chunk_size = Config.metadata_quality_chunk_size()
    chunks = [list(chunk) for chunk in batched(unique_uris, chunk_size)]
    semaphore = asyncio.Semaphore(Config.metadata_quality_max_concurrency())
    timeout = ClientTimeout(total=Config.metadata_quality_timeout())

    async def fetch_chunk(chunk: List[str]) -> Optional[Union[Dict, List]]:
        async with semaphore:
            return await fetch_json_data_with_post(
                url, {"datasets": chunk}, session, timeout
            )

    try:
        results = await asyncio.gather(*(fetch_chunk(chunk) for chunk in chunks))
    except (ClientError, asyncio.TimeoutError):
        logging.warning(
            f"Unable to fetch dataset scores for {len(unique_uris)} datasets",
            exc_info=True,
        )
        return dict()

    if not all(isinstance(result, Dict) for result in results):
        logging.warning(
            f"Missing dataset scores for {len(unique_uris)} datasets in "
            f"{len(chunks)} chunk(s)"
        )
        return dict()

    return merge_dataset_score_aggregates(results)  # type: ignore[arg-type]


def merge_dataset_score_aggregates(results: List[Dict]) -> Dict:
    """Combine aggregate responses, weighting each by its number of scored datasets."""
    total_count = 0
    totals: Dict[str, Dict[str, float]] = {}

    try:
        for result in results:
            count = int(result.get("count", 0))
            if count <= 0:
                continue
            total_count += count
            for agg in result.get("aggregations", []):
                dimension = totals.setdefault(
                    agg["id"], {"score": 0.0, "max_score": 0.0}
                )
                dimension["score"] += float(agg["score"]) * count
                dimension["max_score"] += float(agg["max_score"]) * count
    except (KeyError, TypeError, ValueError):
        logging.error(f"Bad data from fdk-mqa-scoring-api: {results}", exc_info=True)
        return dict()

    if total_count == 0:
        return dict()

    return {
        "count": total_count,
        "aggregations": [
            {
                "id": dimension_id,
                "score": values["score"] / total_count,
                "max_score": values["max_score"] / total_count,
            }
            for dimension_id, values in totals.items()
        ],
    }


async def _query_report(query: str, session: ClientSession) -> List:
    """Query report metrics from fdk-sparql-service."""
    response = await query_sparql_service(query, session)
    results = response.get("results")
    bindings = results.get("bindings") if results else []
    return bindings if bindings else []


async def query_general_dataset_report_metrics(session: ClientSession) -> List:
    """Query datasets report metrics from fdk-sparql-service."""
    return await _query_report(datasets_general_report_query(), session)


async def query_format_dataset_report_metrics(session: ClientSession) -> List:
    """Query datasets report metrics from fdk-sparql-service."""
    return await _query_report(datasets_format_report_query(), session)


async def query_publisher_dataset_report_metrics(session: ClientSession) -> List:
    """Query datasets report metrics from fdk-sparql-service."""
    return await _query_report(datasets_publisher_report_query(), session)


async def query_concepts_report(session: ClientSession) -> List:
    """Query concepts report metrics from fdk-sparql-service."""
    return await _query_report(concepts_report_query(), session)


async def query_data_services_report(session: ClientSession) -> List:
    """Query data services report metrics from fdk-sparql-service."""
    return await _query_report(data_services_report_query(), session)


async def query_information_models_report(session: ClientSession) -> List:
    """Query information models report metrics from fdk-sparql-service."""
    return await _query_report(info_models_report_query(), session)
