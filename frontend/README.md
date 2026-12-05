# NexaATS Streamlit frontend

## Run

From the `frontend` directory:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

The FastAPI backend should be running at `http://127.0.0.1:8000`.

## Important compatibility notes for the uploaded backend

This frontend uses these existing routes:

- `POST /resume_screening/registration`
- `POST /resume_screening/login`
- `POST /resume_screening/upload_documents`
- `POST /resume_screening/resume_parsing`
- `POST /resume_screening/resume_analyzer`
- `POST /resume_screening/ats_optimization`

The frontend sends the JWT in the custom `header` HTTP header, matching the supplied authentication dependency.

### Backend fixes required before the full flow will work

1. **Resume parsing route:** in `routes.py`, pass the full `ResumeJDSchema` to `controller.get_user_data_from_resume(body, db)`, not `body.resume_text`. The controller expects `body.resume_text`.
2. **Resume parsing persistence:** ensure `get_user_data_from_resume` handles the current `UserData` table schema. The supplied table has no active `user_id` column, so do not assume candidate rows are user-linked.
3. **ATS optimization:** FastAPI's two body parameters need a well-defined request schema. Prefer a single Pydantic request model containing `resume_text`, `job_description`, and `match_analysis`, then pass the actual `match_analysis` object to `resume_suggestions`.
4. **Optimization prompt:** in `controller.py`, pass `match_analysis.model_dump()` (or the dict) into the prompt variable, not the `JobMatchAnalysis` class itself.
5. **Custom Gemini key:** the supplied backend creates a global `ChatGoogleGenerativeAI` instance from settings. The UI currently sends `X-Google-API-Key`, but the existing backend does not read it. Add secure per-request LLM construction or a user-scoped configuration mechanism before treating the UI key as active. Avoid logging or returning API keys.
6. **Custom ATS weights:** the current `ResumeJDSchema` has only `resume_text` and `job_description`, and the current `JobMatchAnalysis` hardcodes weights. Add a validated weights model to the analyzer request and calculate the weighted ATS score in backend Python. The frontend recalculates the score for display as a temporary UI fallback, but the backend must be updated so the same score is authoritative and consistent in optimization.
7. Use a single request schema for the analyzer that includes the two text fields and weights. Update the route/controller together.

Until these backend changes are made, the custom API key and custom weights are visible and validated in the frontend, but the current backend will not apply them to its LLM call or authoritative ATS score.

## Security

- The JWT and custom key are held in Streamlit session state only.
- Do not commit secrets to Git.
- For a public deployment, use HTTPS, secure secret handling, and per-user authorization/rate limits.
