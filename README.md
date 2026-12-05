# DineSmart Restaurant Discovery and Recommendation Platform

DineSmart is a restaurant discovery and recommendation application developed for DSC5003 using **Vue 3 + FastAPI + PostgreSQL**. Users can create an account, sign in, search and filter restaurants, view restaurant details, save favorites, post ratings and reviews, set cuisine preferences, and receive recommendations.

This guide is for users downloading the project from GitHub for the first time. Start PostgreSQL, then run the backend and frontend in separate terminals. Use the SQL and CSV files in the repository to set up a local database with your own credentials.

## 1. Project Structure

```text
.
├── README.md
├── backend/
│   ├── requirements.txt  # Python dependencies
│   ├── run.py  # Backend entry point on port 8000
│   ├── app/
│   │   ├── main.py  # FastAPI application and route registration
│   │   ├── auth.py  # Password hashing and JWT validation
│   │   ├── db_config.py  # PostgreSQL connection configuration
│   │   ├── routers/  # APIs for sign-in, restaurants, favorites, reviews, preferences, and more
│   │   ├── schemas/  # Request validation
│   │   └── database/  # Interfaces, database factory, PostgreSQL queries, and recommendations
│   └── tests/
│       └── test_postgres_integration.py
├── frontend/
│   ├── package.json
│   ├── package-lock.json  # Locks frontend dependency versions
│   ├── vite.config.js  # Proxies /api requests to the backend on port 8000
│   ├── index.html
│   └── src/
│       ├── main.js  # Frontend entry point
│       ├── App.js
│       ├── views/  # Home, search, details, sign-in, favorites, preferences, and other views
│       ├── components/  # Shared components
│       ├── router/  # Page routing and authentication checks
│       ├── api/  # Axios request wrappers
│       ├── stores/  # User authentication state
│       └── assets/  # Styles and icons
├── database/
│   ├── schema_postgresql.sql  # Complete schema for a new database
│   ├── import_data.py  # Imports CSV data and recalculates restaurant ratings
│   ├── migrate_review_details.py  # Upgrades review fields in an existing database
│   ├── recalculate_ratings.py  # Recalculates ratings in an existing database
│   └── migrations/  # SQL migrations and rating maintenance scripts
├── data/output/  # CSV files for database initialization
└── report/  # Report and project review materials, excluded from runtime
```

The frontend uses JavaScript Vue components (`App.js`, `views/*.js`) instead of `.vue` single-file components. The recommendation logic runs in `backend/app/database/postgres_repo.py` as part of the backend.

Requests flow from the browser through the Vue frontend and `/api` to FastAPI and PostgreSQL. The JSON response is rendered on the page.

## 2. Prerequisites

Install the following software and verify that the corresponding commands run in your terminal.

| Software | Recommended environment | Verification commands |
|---|---|---|
| Python | 3.11–3.13. The project has been run with 3.13. | `python3 --version` (use `py --version` on Windows) |
| Node.js and npm | Node.js 22 LTS recommended | `node --version`, `npm --version` |
| PostgreSQL | Version 15 or later recommended, with the psql client | `psql --version` |
| Git | Optional if downloading the ZIP archive | `git --version` |

On macOS, you can use Postgres.app. On Windows, use the PostgreSQL installer. After installation, start PostgreSQL and record the **database username, password, and port** for your local installation. These settings are independent of your GitHub account and your application login.

An internet connection is required when you first install dependencies. The frontend also loads Google Fonts over the network and uses browser fallback fonts if loading fails.

## 3. Download the Project

On the GitHub repository page, select **Code → Download ZIP**. Extract the archive and open the folder containing this README. You can also copy the repository's HTTPS URL and download it using `git clone`.

The project root is the directory containing `backend`, `frontend`, `database`, and `data`. Substitute the path on your own machine in the following examples.

```bash
cd /your-path/restaurant-platform
```

Windows PowerShell example

```powershell
cd C:\your-path\restaurant-platform
```

## 4. Install Backend Dependencies

Run these commands from the project root.

**macOS / Linux**

```bash
python3 -m venv backend/.venv
source backend/.venv/bin/activate
python -m pip install -r backend/requirements.txt
```

**Windows PowerShell**

```powershell
py -m venv backend/.venv
.\backend\.venv\Scripts\Activate.ps1
python -m pip install -r backend/requirements.txt
```

If PowerShell blocks the activation script, use the virtual environment's Python interpreter directly.

```powershell
.\backend\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
```

You can use that interpreter in place of `python` in the remaining commands. Create a fresh virtual environment on your machine and keep `.venv` out of uploads and transfers between computers.

## 5. Configure the Database Connection

Set the variables in the same terminal you used to install the backend dependencies. The examples assume PostgreSQL is running locally on port 5432 with the username `postgres`. Adjust the settings to match your installation.

**macOS / Linux**

```bash
export PGHOST=localhost
export PGPORT=5432
export PGDATABASE=restaurant5003
export PGUSER=postgres
```

**Windows PowerShell**

```powershell
$env:PGHOST = 'localhost'
$env:PGPORT = '5432'
$env:PGDATABASE = 'restaurant5003'
$env:PGUSER = 'postgres'
```

**Set the password variable only if your database requires a password.** Replace the placeholder with your database password.

```bash
# macOS / Linux
export PGPASSWORD='your-database-password'
```

```powershell
# Windows PowerShell
$env:PGPASSWORD = 'your-database-password'
```

If your local installation permits passwordless connections, leave `PGPASSWORD` unset. To remove a previously set value, use `unset PGPASSWORD` on macOS or Linux, or `Remove-Item Env:PGPASSWORD -ErrorAction SilentlyContinue` in PowerShell.

- Environment variables apply only to the current terminal and the processes it starts. Set them again when you open a new terminal.
- The application does **not automatically read a `.env` file**. Set the variables in your terminal for them to take effect.
- The application also supports `DATABASE_URL`, which takes precedence over the `PG*` variables. Check whether `DATABASE_URL` is set if the application still connects to the old database after you update those variables.
- `JWT_SECRET` is the application's token-signing secret and is independent of the database password. For local single-process use, you can leave it unset. The backend then generates a new secret each time it restarts, so users must sign in again. To preserve sessions across restarts or run multiple processes, set and keep your own long, random secret. Keep real secrets out of version control.

## 6. Create the Database and Import Data

Make sure PostgreSQL is running and your terminal is at the project root with the environment variables from Section 5 set.

Use these steps **only to initialize a new, empty database**. If you already have project data, skip to Section 7.

```bash
psql -d postgres -v ON_ERROR_STOP=1 -c "CREATE DATABASE restaurant5003 ENCODING 'UTF8';"
psql -d restaurant5003 -v ON_ERROR_STOP=1 -f database/schema_postgresql.sql
python database/import_data.py
```

These commands work on macOS, Linux, and Windows PowerShell with the Python virtual environment activated. If you choose a different database name, update both `PGDATABASE` and the occurrences of `restaurant5003` in the commands. Your database role needs permission to create databases. If it lacks this permission, create an empty database in advance through pgAdmin with a suitably privileged account or ask your database administrator to create it.

The import script reads `data/output/*.csv`, imports the data in foreign-key dependency order, and recalculates restaurant ratings. On success it prints the row counts for each table and the message “全部导入完成” (“All data imported successfully”). A failed import rolls back the entire import, while tables created by the schema script remain in place. After correcting the error, retry the import if those tables are still empty.

Check whether the database contains restaurant data.

```bash
psql -d restaurant5003 -c "SELECT COUNT(*) AS restaurant_count FROM restaurant;"
```

`user_cuisine_score.csv` is supplementary data. Initialization uses `user_preference.csv` and skips a separate import of `user_cuisine_score.csv`. The favorites and menu tables are initially empty by design.

## 7. Run the Application

### Terminal 1 — Start the Backend

Make sure PostgreSQL is running. From the project root, activate the virtual environment and set the connection variables from Section 5.

```bash
cd backend
python run.py
```

On Windows, you can also run the virtual environment's Python directly. Start from the project root.

```powershell
cd backend
.\.venv\Scripts\python.exe run.py
```

When the terminal shows `Uvicorn running on http://0.0.0.0:8000`, the backend is running. Open the following endpoints in your browser.

- Health check at [http://127.0.0.1:8000/api/health](http://127.0.0.1:8000/api/health) should return `{"status":"ok","database":"postgresql"}`.
- API documentation is available at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

### Terminal 2 — Install and Start the Frontend

Open a separate terminal and go to the project's `frontend` directory.

```bash
cd /your-path/restaurant-platform/frontend
npm ci
npm run dev
```

On Windows, use your local Windows path in the `cd` command. `npm ci` installs dependencies from the repository's lockfile. Run it after downloading the project or when dependencies change. For routine startup, run `npm run dev`.

Open the **Local** address printed in the terminal, typically [http://localhost:5173](http://localhost:5173). Vite may choose a different port if the default is in use. Use the address shown in the terminal.

Vite proxies `/api` requests to `http://127.0.0.1:8000`, so keep both terminals running. Press `Ctrl + C` in each terminal to stop its service.

### Routine Startup

1. Start PostgreSQL.
2. In Terminal 1, activate the Python virtual environment, set the database variables, go to `backend`, and run `python run.py`.
3. In Terminal 2, go to `frontend` and run `npm run dev`.
4. Open the address printed by the frontend terminal. Database creation, CSV import, and dependency installation are one-time setup steps for an unchanged installation.

### Optional Startup Without npm

Once the backend is running, you can also open [http://127.0.0.1:8000](http://127.0.0.1:8000) directly. This entry point loads Vue and other dependencies through the `esm.sh` CDN and requires access to that CDN. For the course demonstration, use the separate backend and frontend startup described above.

## 8. First-Time Use and Functional Checks

**Register a new account** in the application before testing sign-in. The PINs for users imported from CSV are incompatible with the application's password hashing, so imported accounts cannot sign in using those PINs.

1. Verify that the home page displays restaurants and recommendations.
2. Search for restaurants, filter by district, cuisine, or restaurant type, and change the sort order.
3. Open a restaurant's details and check its ratings and reviews.
4. After signing in, save a restaurant and verify that it appears on the Favorites page.
5. Post a rating and review. Optionally enter spending per person and recommended dishes.
6. Set your cuisine preferences, then return to the home page to see the recommendations.

The source data contains no restaurant prices, so price filtering is disabled and prices are excluded from recommendations. The menu table has no initial data, and missing restaurant subtype attributes appear as unknown. Recommendations currently exclude browsing history. These are expected limitations with a successful import.

## 9. Test and Build

From the **project root**, run the following command in a terminal with the backend virtual environment activated and the database connection variables set.

```bash
python backend/tests/test_postgres_integration.py
```

The test creates a separate, randomly named schema in the configured database, imports the CSV files, and checks search, restaurant-type filtering, registration, idempotent favoriting, reviews, preference rollback, and recommendations. It deletes the temporary schema afterward and leaves the existing application tables untouched. The database role needs `CREATE SCHEMA` permission. Successful checks produce output beginning with `PASS:`.

Build the frontend to verify that it packages successfully.

```bash
cd frontend
npm run build
```

The build output is written to `frontend/dist/`. Continue using `npm run dev` for the local workflow in this guide. The current FastAPI entry point serves source files and does not automatically switch to `dist`. For a production deployment, configure static file serving and API forwarding separately.

## 10. Migrate an Existing Database

Use this section when upgrading an older database while retaining its data. Skip it if you initialized the database with the current schema.

From the project root, activate the virtual environment, set the database connection variables, and run the following commands.

```bash
python database/migrate_review_details.py
python database/recalculate_ratings.py
```

The first script adds the review fields for spending per person and recommended dishes and can be rerun safely. The second recalculates each stored restaurant rating using all reviews. Use these migration scripts to upgrade an existing database and reserve the full schema creation script for new databases.

## 11. Troubleshooting

| Symptom | What to check |
|---|---|
| `psql: command not found` or psql is unrecognized | Add PostgreSQL's `bin` directory to PATH or use the full path to psql. With Postgres.app, the client is typically under `Contents/Versions/latest/bin` in the installation directory. |
| Database `Connection refused` | Start PostgreSQL and check that its port matches `PGPORT`. |
| `password authentication failed` / `no password supplied` | Verify your local database username and password, and set `PGUSER` and `PGPASSWORD` accordingly. |
| `role ... does not exist` | Set `PGUSER` to a role that exists in your local PostgreSQL installation. |
| `database ... does not exist` | Create the database as described in Section 6 and check `PGDATABASE`. |
| `relation ... does not exist` | Check whether the schema has been created and whether you are connected to the intended database. |
| `relation ... already exists` / duplicate primary key | Initialization may have already run. If the data is complete, start the application as described in Section 7 and skip the import. |
| `ModuleNotFoundError` | Confirm that you are using the backend virtual environment and have installed the dependencies listed in `backend/requirements.txt`. |
| Frontend Network Error or proxy error | Check that the backend is running on port 8000 and verify the frontend proxy configuration. |
| Blank page at the port 8000 address | Check CDN connectivity, or run `npm ci` and `npm run dev` and open the Vite address. |
| `review.spend_per_person` does not exist | The existing database needs the migration in Section 10. |
| Session suddenly expires | Without a fixed `JWT_SECRET`, restarting the backend invalidates existing tokens. Sign in again. |
| Port 8000 is in use | Stop the previous backend process. If you change the backend port, update the proxy target in `frontend/vite.config.js` as well. |

Start with the specific error in the **backend terminal**, then check the frontend terminal and the Network panel in your browser's developer tools.

## 12. Recommendation Logic

SQL scores all candidate restaurants before ranking them and selecting the top K. Search results are paginated after sorting.

```text
Search ranking score = 0.80 × Confidence-adjusted rating + 0.20 × Popularity
Recommendation score= 0.50 × Cuisine match + 0.50 × Search ranking score
```

- **Cuisine match** is the user's highest preference score for any of the restaurant's cuisines, divided by 5. It is 0 if the user has no matching preference.
- **Confidence-adjusted rating** is `(review count × actual mean rating + 20 × 3.5) / (review count + 20) / 5`. It is 0 when there are no reviews. The interface displays the actual mean rating and uses the confidence-adjusted rating for ranking only.
- **Popularity** is `min(1, ln(1 + review count + favorite count) / ln(101))`.
- Recommendations for signed-out users and users without preferences are based on ratings and popularity.
- Manually setting preferences replaces the current selection and assigns 5 points to each selected cuisine. Favoriting adds 0.2 points. Reviews of 5, 4, 3, 2, and 1 stars adjust the score by +0.3, +0.1, 0, −0.1, and −0.3, respectively. Scores are bounded between 0 and 5. If there is no existing preference for the cuisine, the baseline is 1 point. Favoriting an already saved restaurant adds no points, and removing a favorite deducts no points.
- Imported preference scores start from historical average ratings. Subsequent scores represent user interest. Restaurant listings, detail views, and recommendations aggregate ratings from `review` in real time.

## 13. Repository Contents

To run the project, users need the backend and frontend source code, the Python requirements file, the frontend dependency manifest and lockfile, the database SQL and scripts, and the CSV files under `data/output/`. Include the initialization data alongside the source code.

`.gitignore` excludes `.venv/`, `node_modules/`, `frontend/dist/`, Python caches, `.DS_Store`, and `.env`. Keep local passwords and real signing secrets out of version control. Anyone downloading the project should set up their own environment and database using this guide.
