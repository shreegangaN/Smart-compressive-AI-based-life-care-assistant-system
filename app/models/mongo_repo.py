# # app/models/mongo_repo.py
# from datetime import datetime
# from .db import get_db

# class Repo:
#     def __init__(self):
#         self.db = get_db()

#     # --- USERS ---
#     def create_user(self, user_dict):
#         user_dict["created_at"] = datetime.utcnow()
#         res = self.db.users.insert_one(user_dict)
#         return str(res.inserted_id)

#     def find_user_by_phone(self, phone):
#         return self.db.users.find_one({"phone": phone})

#     # --- HISTORY ---
#     def save_history(self, rec):
#         rec["created_at"] = datetime.utcnow()
#         res = self.db.history.insert_one(rec)
#         return str(res.inserted_id)

#     def list_history_for_user(self, user_id):
#         return list(self.db.history.find({"user_id": user_id}).sort("created_at", -1))
