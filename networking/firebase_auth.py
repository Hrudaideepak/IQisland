class FirebaseAuth:
    def __init__(self):
        self.user_id = None
        self.token = None

    def sign_in_anonymously(self):
        # Placeholder for Firebase anonymous auth
        self.user_id = "anon_user_123"
        self.token = "fake_token_abc"
        return self.user_id

    def get_token(self):
        return self.token
