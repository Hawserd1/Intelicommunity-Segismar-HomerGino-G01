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

Community sections, section following, discussions, replies, discussion tags, voting, bookmarks, and content reports are available from the dashboard. Search sections by name or description and sort by name, recency, or popularity (followers, then discussion count). Search discussions by title, body, section, author, or tag; filter by section or tag; and sort by newest, oldest, or most discussed (reply count). Signed-in users can upvote or downvote discussions and individual replies, change their vote, or remove it by selecting the same vote again; each user can have at most one vote per item. Vote totals are visible to everyone. Signed-in users can bookmark discussions and manage their saved discussions from the dashboard. Authors receive in-app notifications for replies to their discussions and new votes on their discussions or replies; notifications appear in the signed-in inbox and can be marked as read. Members can report discussions or replies for moderator review; moderators can mark reports reviewed or dismissed, redact reported replies while preserving report history, and view summaries of report counts, most-reported users, and discussions per section. Reply authors can edit or delete their own replies; deleting a reply redacts its text while preserving report records. The initial migration seeds Programming, Engineering, Cooking, Music, and Language sections; administrators can add more sections through Django admin. Users can browse sections and discussions, while signing in is required to follow a section, post, reply, vote, bookmark, delete a reply, or report content. Authors can edit or delete their discussions; moderators and application administrators can also manage discussions. Discussion authors can enter up to five comma-separated tags; tags are normalized and reused, and each tag links to discussions using it. Platform settings remain planned and show a friendly HTTP 501 page until implemented. Unknown feature links return HTTP 404.

## Running tests

Run the full Django test suite from the project root:

```powershell
.\.venv\Scripts\python.exe manage.py test
```

Django uses a separate test database. Make sure your PostgreSQL connection can create and drop that database, and avoid using production data for tests. Add `--keepdb` to reuse the test database between runs.

## Submission links and demonstration accounts

- **Deployment URL:** Pending Render deployment.
- **GitHub repository:** https://github.com/Hawserd1/Intelicommunity-Segismar-HomerGino-G01

The PD2/PD3 reports list these demonstration usernames. Their availability on the hosted database must be verified after deployment. Reset each to a unique, disposable test password before sharing access. Do not publish passwords, the private Django superuser password, or production secrets in this public repository; share test passwords with the instructor through an approved private channel.

| Application role | Test username | Test password |
| --- | --- | --- |
| Standard User | Gino | Not published; reset after verification |
| Moderator | Anthony | Not published; reset after verification |
| Administrator | Homer | Not published; reset after verification |

## Render deployment (prepared; not yet deployed)

The deployment configuration is prepared to use Render for the Django web service and Supabase for PostgreSQL. The following steps have not yet been performed:

1. Push the project to GitHub and create a Render **Web Service** connected to the repository.
2. Set the Render build command to `bash build.sh`.
3. Set the start command to:

   ```text
   python -m gunicorn intelicommunity.wsgi:application --bind 0.0.0.0:$PORT
   ```

4. Add these environment variables to the Render service. Use your actual Supabase connection values; do not commit them to Git:

   - `DJANGO_SECRET_KEY`: generate a new secret key for production.
   - `DJANGO_DEBUG`: `False`
   - `DJANGO_ALLOWED_HOSTS`: your Render hostname, such as `your-service.onrender.com`
   - `DJANGO_CSRF_TRUSTED_ORIGINS`: the HTTPS origin, such as `https://your-service.onrender.com`
   - `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, and `POSTGRES_PORT`: the database values from Supabase.
   - `POSTGRES_SSLMODE`: `require`

When `DJANGO_DEBUG=False`, Django trusts Render's forwarded HTTPS protocol, redirects HTTP requests to HTTPS, and marks session and CSRF cookies as secure. The build script installs the dependencies, collects static files, and applies pending migrations.

After the first successful deploy:

1. Open the Render Shell and run `python manage.py createsuperuser` to create a private Django admin account.
2. Register separate demonstration accounts for Standard User, Moderator, and Administrator. In Django admin, assign their application roles. These roles are separate from Django's staff/superuser permissions.
3. Use those accounts to create representative discussions and replies in the seeded community sections, then exercise the relevant core-feature actions. Use unique passwords and share them only with the instructor; do not commit them.