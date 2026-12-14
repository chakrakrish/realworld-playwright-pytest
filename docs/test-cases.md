# Test cases

Every automated test carries the ID below in its name, so a failing test points straight to the case it covers.

| ID | Layer | Case | Priority |
| --- | --- | --- | --- |
| API-U01 | API | Registering returns a token and the profile that was sent | Smoke |
| API-U03 | API | Logging in with valid credentials returns a token | Smoke |
| API-U04 | API | Logging in with a wrong email or password fails | High |
| API-U05 | API | The current-user endpoint needs a valid token (401 otherwise) | High |
| API-A01 | API | Creating an article returns every field, tags and author | Smoke |
| API-A02 | API | Creating an article without a token is refused (401) | High |
| API-A03 | API | Title, description and body are required (422) | Medium |
| API-A04 | API | The author can update their article | High |
| API-A05 | API | Another user cannot update or delete it (401/403, or 404 on the isolated demo), and it stays unchanged | High |
| API-A06 | API | A deleted article returns 404 | Medium |
| API-A07 | API | Filtering by author lists only that author's articles | Medium |
| API-C01 | API | A comment is added and appears in the list | Medium |
| UI-L01 | UI | A user can sign in and sees their name in the navigation | Smoke |
| UI-L02 | UI | A wrong password shows an error and keeps the user signed out | High |
| UI-A01 | UI + API | An article published in the UI is stored exactly as typed | Smoke |
| UI-A02 | UI | An article created through the API renders in the UI | High |
| UI-C01 | UI | A signed-in user can comment on an article | Medium |
| UI-A03 | UI + API | The author can delete an article; the API then returns 404 | High |

**Not covered:** a duplicate email. The hosted demo isolates every account, so the same email can register twice there.
