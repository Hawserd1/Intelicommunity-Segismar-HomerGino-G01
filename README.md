# Intelicommunity-Segismar-HomerGino-G01

## Local setup

1. Install the project dependencies:

   ```powershell
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env`:

   ```powershell
   Copy-Item .env.example .env
   ```

   Set your Supabase PostgreSQL connection details and replace `DJANGO_SECRET_KEY` with a generated key:

   ```powershell
   .\.venv\Scripts\python.exe -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
   ```

   Keep `.env` private; it is excluded from Git. Put database credentials and Supabase keys there, not in source files. Only commit `.env.example`, and keep its values as placeholders. Use `DJANGO_DEBUG=True` only for local development.

3. Create and apply database migrations:

   ```powershell
   .\.venv\Scripts\python.exe manage.py makemigrations
   .\.venv\Scripts\python.exe manage.py migrate
   .\.venv\Scripts\python.exe manage.py createsuperuser
   ```

4. Start the development server:

   ```powershell
   .\.venv\Scripts\python.exe manage.py runserver
   ```

The site root redirects to the login page; other unknown URLs use the custom 404 page.

The account feature includes registration, login/logout, a protected profile, and separate Standard User, Moderator, and Administrator dashboards. Users can open only the dashboard matching their application role. All three dashboards show sections the signed-in user follows; Moderator dashboards also show pending reports, and Administrator dashboards show account and platform totals. Assign the initial Administrator application role through Django admin; Administrators can then assign application roles from User management. Application roles do not grant Django admin access, which is independently controlled by Django's `is_staff`, `is_superuser`, and model permissions. Field Expert and Creative Professional describe a Standard User's interests or expertise; they are not privileged roles.

Community sections, section following, discussions, replies, discussion tags, voting, bookmarks, and content reports are available from the dashboard. Search sections by name or description and sort by name, recency, or popularity (followers, then discussion count). Search discussions by title, body, section, author, or tag; filter by section or tag; and sort by newest, oldest, or most discussed (reply count). Signed-in users can upvote or downvote discussions and individual replies, change their vote, or remove it by selecting the same vote again; each user can have at most one vote per item. Vote totals are visible to everyone. Signed-in users can bookmark discussions and manage their saved discussions from the dashboard. Authors receive in-app notifications for replies to their discussions and new votes on their discussions or replies; notifications appear in the signed-in inbox and can be marked as read. Members can report discussions or replies for moderator review; moderators can mark reports reviewed or dismissed, redact reported replies while preserving report history, and view summaries of report counts, most-reported users, and discussions per section. Reply authors can edit or delete their own replies; deleting a reply redacts its text while preserving report records. The initial migration seeds Programming, Engineering, Cooking, Music, and Language sections. Any signed-in member can request a new section; moderators and administrators can also create sections directly and approve creation requests. Members can request that a section be archived, with approval restricted to administrators. Archiving hides a section from the active directory and prevents new follows, discussions, and replies while preserving its existing discussions for reading. Users can browse sections and discussions, while signing in is required to follow a section, post, reply, vote, bookmark, delete a reply, or report content. Authors can edit or delete their discussions; moderators and application administrators can also manage discussions. Discussion authors can enter up to five comma-separated tags; tags are normalized and reused, and each tag links to discussions using it. Platform settings remain planned and show a friendly HTTP 501 page until implemented. Unknown feature links return HTTP 404.

## Running tests

Run the full Django test suite from the project root:

```powershell
.\.venv\Scripts\python.exe manage.py test
```

Django uses a separate test database. Make sure your PostgreSQL connection can create and drop that database, and avoid using production data for tests. Add `--keepdb` to reuse the test database between runs.

## Deployment and submission links

- **Live deployment:** [https://intelicommunity.onrender.com](https://intelicommunity.onrender.com)
- **GitHub repository:** https://github.com/Hawserd1/Intelicommunity-Segismar-HomerGino-G01
- **Final SRS:** [Intelicommunity-Segismar-HomerGino-G1-SRS.pdf](docs/Intelicommunity-Segismar-HomerGino-G1-SRS.pdf) (includes the post-deployment account-verification update)
- **Host:** Render Web Service, deployed from `main`
- **Database:** Supabase PostgreSQL

The public login page was reachable over HTTPS on December 6, 2026. A request to an invalid URL returned Intelicommunity's branded 404 page, and the login page's hashed CSS asset returned HTTP 200. These checks confirm public availability and static-file delivery at the time checked. The project team has also confirmed that all three listed demonstration accounts work on the live deployment; this does not constitute end-to-end testing of every feature.

The Render free instance was selected during setup. Free instances can spin down after inactivity, so the first request after a period of inactivity may be delayed. Confirm that this hosting plan meets the course availability requirement.

## Demonstration accounts

The PD2/PD3 reports list these usernames. All three accounts have been confirmed to work on the live deployment. Keep their passwords private and share them with the instructor only through an approved private channel. Never publish passwords, the Django superuser password, or production secrets in this public repository.

| Application role | Test username | Password | Live verification |
| --- | --- | --- | --- |
| Standard User | Gino | Not published | Verified |
| Moderator | Anthony | Not published | Verified |
| Administrator | Homer | Not published | Verified |

## Render deployment configuration

The live Render Web Service is connected to this repository's `main` branch and uses Supabase PostgreSQL. For redeployment, the service is configured with:

- **Build command:** `bash build.sh`
- **Start command:** `python -m gunicorn intelicommunity.wsgi:application --bind 0.0.0.0:$PORT`
- **Environment variables:** `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS`, `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, `POSTGRES_PORT`, and `POSTGRES_SSLMODE`.

Keep all secret values in Render's environment settings and in a private local `.env` file only; never commit them. `DJANGO_DEBUG` is set to `False`; configure `DJANGO_ALLOWED_HOSTS` with the Render hostname and `DJANGO_CSRF_TRUSTED_ORIGINS` with its HTTPS origin. `POSTGRES_SSLMODE` should be `require`.

The `build.sh` script installs requirements, runs `collectstatic`, and applies migrations. The local automated suite previously passed 75 Django tests with `--keepdb`; that result is not a substitute for verifying the deployed workflows.

## Remaining live verification

1. Verify the migration result in the Render deploy logs.
2. If Django admin access is needed, ensure a private Django superuser exists. Render's free instance does not provide Shell/SSH access; use a secure management-command workflow connected to Supabase or a plan that provides shell access. A Django application role named Administrator is separate from Django superuser permission.
3. Add representative discussions and replies, then verify remaining core workflows such as posting, voting, bookmarks, notifications, reporting, and moderation.
4. Share only disposable test passwords with the instructor through an approved private channel.