from django.conf import settings
import requests


class PartnerAPIClient:
    def __init__(self, base_url=None, token=None, timeout=None):
        self.base_url = (base_url or getattr(settings, "PARTNER_API_BASE_URL", "")).rstrip("/")
        self.token = token if token is not None else getattr(settings, "PARTNER_API_TOKEN", "")
        self.timeout = timeout or getattr(settings, "PARTNER_API_TIMEOUT", 5)

    def _headers(self):
        headers = {"Accept": "application/json", "Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def _request(self, method, path, params=None, payload=None):
        url = f"{self.base_url}/{path.lstrip('/')}"
        try:
            resp = requests.request(
                method=method,
                url=url,
                headers=self._headers(),
                params=params,
                json=payload,
                timeout=self.timeout,
            )
            data = resp.json() if resp.content else {}
            if 200 <= resp.status_code < 300:
                return {"ok": True, "status": resp.status_code, "data": data}
            return {
                "ok": False,
                "status": resp.status_code,
                "error": data.get("detail") or data.get("error") or f"Error HTTP {resp.status_code}",
                "data": data,
            }
        except requests.RequestException as exc:
            return {"ok": False, "status": None, "error": f"Sin conexión con sistema externo: {exc}", "data": None}

    def listar_solicitudes_reposicion(self):
        return self._request("GET", "solicitudes-reposicion/")

    def listar_vehiculos_disponibles(self):
        return self._request("GET", "vehiculos/disponibles/")

    def enviar_aviso_despacho(self, id_solicitud, sku, cantidad_enviada, patente=None):
        payload = {
            "id_solicitud": id_solicitud,
            "sku": sku,
            "cantidad_enviada": cantidad_enviada,
            "estado": "DESPACHADO",
        }
        if patente:
            payload["patente"] = patente
        return self._request("POST", "avisos-despacho/", payload=payload)