from typing import List, Optional
from pydantic import BaseModel
import httpx


# =========================
# MODELOS (DOMINIO LIMPIO)
# =========================

class DataTareas(BaseModel):
    task_name: str
    description: Optional[str]
    start_date: Optional[str]
    end_date: Optional[str]
    status: str
    members_assigned: List[str]


class DataFases(BaseModel):
    phase_name: str
    start_date: Optional[str]
    end_date: Optional[str]
    status: str
    members_assigned: List[str]
    tasks: List[DataTareas]


# =========================
# SERVICIO TRELLO
# =========================

class TrelloService:

    def __init__(self, api_key: str, token: str, board_id: str):
        self.api_key = api_key
        self.token = token
        self.board_id = board_id

    # -------------------------
    # FETCH: LISTAS (FASES)
    # -------------------------
    async def get_lists(self) -> List[dict]:
        url = f"https://api.trello.com/1/boards/{self.board_id}/lists"

        params = {
            "key": self.api_key,
            "token": self.token,
            "fields": "id,name"
        }

        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            return response.json()

    # -------------------------
    # FETCH: CARDS (TAREAS)
    # -------------------------
    async def get_cards(self) -> List[dict]:
        url = f"https://api.trello.com/1/boards/{self.board_id}/cards"

        params = {
            "key": self.api_key,
            "token": self.token,
            "fields": "name,desc,start,due,dueComplete,idList",
            "members": "true",
            "member_fields": "fullName",
        }

        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            return response.json()

    # -------------------------
    # MÉTODO PRINCIPAL
    # -------------------------
    async def get_project_data(self) -> List[DataFases]:
        lists = await self.get_lists()
        cards = await self.get_cards()

        return self._map_trello_to_domain(lists, cards)

    # =========================
    # MAPPER (CORE DEL SISTEMA)
    # =========================

    def _map_trello_to_domain(
        self,
        lists: List[dict],
        cards: List[dict]
    ) -> List[DataFases]:

        fases: List[DataFases] = []

        for lista in lists:
            tareas_fase: List[DataTareas] = []

            for card in cards:
                if card["idList"] == lista["id"]:

                    tarea = DataTareas(
                        task_name=card["name"],
                        description=card.get("desc"),
                        start_date=card.get("start"),
                        end_date=card.get("due"),
                        status=self._map_status(card),
                        members_assigned=[
                            m["fullName"] for m in card.get("members", [])
                        ]
                    )

                    tareas_fase.append(tarea)

            fase = DataFases(
                phase_name=lista["name"],
                start_date=None,
                end_date=None,
                status=self._calculate_phase_status(tareas_fase),
                members_assigned=self._extract_members(tareas_fase),
                tasks=tareas_fase
            )

            fases.append(fase)

        return fases

    # =========================
    # LÓGICA DE NEGOCIO
    # =========================

    def _map_status(self, card: dict) -> str:
        if card.get("dueComplete"):
            return "completed"
        elif card.get("due"):
            return "in_progress"
        else:
            return "pending"

    def _calculate_phase_status(self, tasks: List[DataTareas]) -> str:
        if not tasks:
            return "empty"

        completed = sum(1 for t in tasks if t.status == "completed")

        if completed == len(tasks):
            return "completed"
        elif completed > 0:
            return "in_progress"
        else:
            return "pending"

    def _extract_members(self, tasks: List[DataTareas]) -> List[str]:
        members = set()

        for task in tasks:
            for m in task.members_assigned:
                members.add(m)

        return list(members)