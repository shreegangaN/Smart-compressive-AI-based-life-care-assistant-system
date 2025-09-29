# # app/models/repo.py
# import json
# from typing import Any, Dict, List
# from config import AppConfig
# from .db import init_db_sqlite, get_session
# from .sqlite_repo import History

# class Repo:
#     @staticmethod
#     def init(cfg: AppConfig | None = None):
#         cfg = cfg or AppConfig()
#         init_db_sqlite(cfg.SQLITE_PATH)

#     @staticmethod
#     def save_history(rec: Dict[str, Any]) -> int:
#         """
#         Expected keys for your schema:
#           user_id:int, disease:str, prescription:list[str]|str, remedies:list[str]|str,
#           emergency_flag:bool
#         """
#         s = get_session()
#         try:
#             pres = rec.get("prescription")
#             rems = rec.get("remedies")
#             if isinstance(pres, list):
#                 pres = json.dumps(pres, ensure_ascii=False)
#             if isinstance(rems, list):
#                 rems = json.dumps(rems, ensure_ascii=False)

#             h = History(
#                 user_id=int(rec.get("user_id", 0)),
#                 disease=rec.get("disease") or "",
#                 prescription=pres,
#                 remedies=rems,
#                 emergency_flag=bool(rec.get("emergency_flag", False)),
#             )
#             s.add(h)
#             s.commit()
#             s.refresh(h)
#             return int(h.id)
#         finally:
#             s.close()

#     @staticmethod
#     def list_history_for_user(user_id: int) -> List[History]:
#         s = get_session()
#         try:
#             return (
#                 s.query(History)
#                  .filter(History.user_id == int(user_id))
#                  .order_by(History.created_at.desc())
#                  .all()
#             )
#         finally:
#             s.close()
# app/models/repo.py
import json
from typing import Any, Dict, List
from config import AppConfig
from .db import init_db_sqlite, get_session
from .sqlite_repo import User, History

class Repo:
    @staticmethod
    def init(cfg: AppConfig | None = None):
        cfg = cfg or AppConfig()
        init_db_sqlite(cfg.SQLITE_PATH)

    # ---------- USER ----------
    @staticmethod
    def create_user(user_data: Dict[str, Any]) -> int:
        s = get_session()
        try:
            u = User(
                name=user_data.get("name"),
                age=user_data.get("age"),
                phone=user_data.get("phone"),
                address=user_data.get("address"),
                email=user_data.get("email"),
                password_hash=user_data.get("password_hash"),
            )
            s.add(u)
            s.commit()
            s.refresh(u)
            return int(u.id)
        finally:
            s.close()

    @staticmethod
    def find_user_by_phone(phone: str):
        s = get_session()
        try:
            return s.query(User).filter(User.phone == phone).first()
        finally:
            s.close()

    # ---------- HISTORY ----------
    @staticmethod
    def save_history(rec: Dict[str, Any]) -> int:
        s = get_session()
        try:
            pres = rec.get("prescription")
            rems = rec.get("remedies")
            if isinstance(pres, list):
                pres = json.dumps(pres, ensure_ascii=False)
            if isinstance(rems, list):
                rems = json.dumps(rems, ensure_ascii=False)

            h = History(
                user_id=int(rec.get("user_id", 0)),
                disease=rec.get("disease") or "",
                prescription=pres,
                remedies=rems,
                emergency_flag=bool(rec.get("emergency_flag", False)),
            )
            s.add(h)
            s.commit()
            s.refresh(h)
            return int(h.id)
        finally:
            s.close()

    @staticmethod
    def list_history_for_user(user_id: int) -> List[History]:
        s = get_session()
        try:
            return (
                s.query(History)
                 .filter(History.user_id == int(user_id))
                 .order_by(History.created_at.desc())
                 .all()
            )
        finally:
            s.close()
