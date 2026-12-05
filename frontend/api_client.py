import requests

class APIError(Exception):
    pass

class APIClient:
    def __init__(self, base_url, token=None, timeout=180):
        self.base_url = base_url.rstrip("/")
        self.token = token
        self.timeout = timeout

    def _headers(self, custom_api_key=None):
        headers = {}
        if self.token:
            headers["header"] = self.token
        # Requires backend middleware/controller support; ignored by current backend.
        if custom_api_key:
            headers["X-Google-API-Key"] = custom_api_key
        return headers

    def _request(self, method, path, **kwargs):
        url = f"{self.base_url}/resume_screening/{path.lstrip('/')}"
        try:
            response = requests.request(method, url, timeout=self.timeout, **kwargs)
        except requests.RequestException as exc:
            raise APIError(f"Cannot reach the FastAPI server at {self.base_url}. Start the backend and try again.") from exc
        if response.status_code >= 400:
            try:
                detail = response.json().get("detail") or response.json().get("error")
            except Exception:
                detail = response.text
            if response.status_code == 401:
                raise APIError("Your session may have expired. Sign out and sign in again.")
            raise APIError(f"API error ({response.status_code}): {detail or 'Request failed.'}")
        try:
            return response.json()
        except ValueError:
            return response.text

    def login(self, username, password):
        return self._request("POST", "login", json={"user_name": username, "password": password})

    def register(self, full_name, username, email, password):
        return self._request("POST", "registration", json={
            "full_name": full_name, "user_name": username,
            "email": email, "password": password
        })

    def upload_documents(self, resume, jd, custom_api_key=None):
        files = {
            "resume": (resume.name, resume.getvalue(), "application/pdf"),
            "jd_file": (jd.name, jd.getvalue(), "text/plain"),
        }
        return self._request(
            "POST", "upload_documents", files=files,
            headers=self._headers(custom_api_key)
        )

    def parse_resume(self, resume_text, job_description, custom_api_key=None):
        return self._request(
            "POST", "resume_parsing",
            json={"resume_text": resume_text, "job_description": job_description},
            headers=self._headers(custom_api_key)
        )

    def analyze_resume(self, resume_text, job_description, weights, custom_api_key=None):
        payload = {
            "resume_text": resume_text,
            "job_description": job_description,
            # Current ResumeJDSchema ignores these extra fields. Backend change is required.
            "ats_weights": {
                "skills": weights["Skills"],
                "experience": weights["Experience"],
                "education": weights["Education"],
                "keywords": weights["Keywords"],
            }
        }
        return self._request(
            "POST", "resume_analyzer", json=payload,
            headers=self._headers(custom_api_key)
        )

    def optimize_resume(self, resume_text, job_description, match_analysis, custom_api_key=None):
        # FastAPI currently declares two body parameters named `body` and `match_analysis`.
        payload = {
            "body": {
                "resume_text": resume_text,
                "job_description": job_description,
            },
            "match_analysis": match_analysis,
        }
        return self._request(
            "POST", "ats_optimization", json=payload,
            headers=self._headers(custom_api_key)
        )
