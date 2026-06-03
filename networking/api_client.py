import json

class APIClient:
    def __init__(self, base_url):
        self.base_url = base_url

    def verify_solution(self, puzzle_id, user_solution):
        # Placeholder for API call to Cloud Functions
        print(f"Verifying solution for {puzzle_id} via API...")
        # Simulating API response
        return {"success": True, "reward": {"wood": 5}}
