from typing import Any, Dict, List, Optional

import requests

BASE_URL = "https://parallelum.com.br/fipe/api/v1"
VEHICLE_TYPE = "carros"
TIMEOUT_SECONDS = 15


def _get_json(path: str, params: Optional[Dict[str, Any]] = None) -> Any:
    url = f"{BASE_URL}/{path.lstrip('/')}"
    response = requests.get(url, params=params, timeout=TIMEOUT_SECONDS)
    response.raise_for_status()
    return response.json()


def get_reference_tables() -> List[Dict[str, Any]]:
    return _get_json("tabelas")


def get_brands() -> List[Dict[str, Any]]:
    return _get_json(f"{VEHICLE_TYPE}/marcas")


def get_models(brand_code: str) -> List[Dict[str, Any]]:
    data = _get_json(f"{VEHICLE_TYPE}/marcas/{brand_code}/modelos")
    return data.get("modelos", [])


def get_years(brand_code: str, model_code: str) -> List[Dict[str, Any]]:
    return _get_json(
        f"{VEHICLE_TYPE}/marcas/{brand_code}/modelos/{model_code}/anos"
    )


def get_price(
    brand_code: str,
    model_code: str,
    year_code: str,
    table_code: Optional[str] = None,
) -> Dict[str, Any]:
    params = {"tabela_id": table_code} if table_code else None
    return _get_json(
        f"{VEHICLE_TYPE}/marcas/{brand_code}/modelos/{model_code}/anos/{year_code}",
        params=params,
    )
