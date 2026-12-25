# Stock Sector Dashboard

Clean repository for the Stock Sector Dashboard.

## Current setup
- The dashboard is hosted on Streamlit Community Cloud.
- Excel workbooks are intended to live in the Google Drive folder configured below.
- GitHub Actions generates workbooks and sends them to Google Drive through Google Apps Script.
- Streamlit downloads the latest workbooks when a session starts.
- The workflow schedule remains paused until the Apps Script web app and secrets are configured and tested.
- The previous repository remains unchanged.

## Google Drive folder
Folder ID: `1zALcsw03YlpXwVtFduPL_8QUySZMhC81`

## One-time Google Apps Script setup
1. Sign in to the Google account that owns or can edit the Drive folder.
2. Open https://script.google.com and create a new project.
3. Copy the contents of `google_apps_script/Code.gs` from this repository into the Apps Script editor and save.
4. In the function selector at the top, choose `initializeSettings` and click **Run** once. Approve Google's permission request. This automatically saves your Drive folder ID and creates a private access token.
5. Open **Execution log** and copy the token shown there. Keep it private.
6. Select **Deploy** → **New deployment** → **Web app**.
7. Set **Execute as** to **Me**. Set access to **Anyone** so GitHub Actions and Streamlit can call the endpoint; the script checks the private access token on every request.
8. Deploy and copy the Web app URL ending in `/exec`.

## Add secrets
In the GitHub repository, open **Settings** → **Secrets and variables** → **Actions** and add:
- `APPS_SCRIPT_URL` = the Web app URL ending in `/exec`
- `APPS_SCRIPT_TOKEN` = the same random token saved in Apps Script Script Properties

In Streamlit Community Cloud, open this app's **Settings** → **Secrets** and add:
```toml
APPS_SCRIPT_URL = "YOUR_APPS_SCRIPT_WEB_APP_URL"
APPS_SCRIPT_TOKEN = "YOUR_LONG_RANDOM_TOKEN"
```

Do not commit the token or paste it into chat.

## Test before scheduling
1. Add both GitHub Actions secrets.
2. In GitHub, open **Actions** → **Run Stock Dashboard Engine** → **Run workflow**.
3. Confirm the run completes and the Excel files appear in the Drive folder.
4. Add the two Streamlit secrets and restart the app.
5. Confirm the dashboard loads its workbooks from Drive.

Only after both tests pass should the three daily schedule times be restored (11 AM, 2 PM and 7 PM India time).
