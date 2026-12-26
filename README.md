# Stock Sector Dashboard – How It Works and How to Manage It

This guide is written for the person who looks after the dashboard, even if they do not write code. It explains where the data comes from, how it reaches the dashboard, what to check when something goes wrong, and which settings need care.

## 1. What this setup does

The dashboard displays stock and sector analysis using Excel workbooks.

The important principle is:

**Google Drive is the main storage place for the latest Excel workbooks. GitHub stores the instructions and dashboard program, not the changing Excel data.**

This arrangement avoids filling GitHub with a new copy of every Excel workbook whenever the data is refreshed.

## 2. The four parts – in plain English

| Part | What it does | Where to find it |
|---|---|---|
| GitHub repository | Holds the dashboard program, data-generation program and setup instructions. | This repository: `stock-sector-dashboard-2` |
| GitHub Actions | Runs the data-generation program automatically at the scheduled times. | Repository → Actions |
| Google Drive | Keeps the latest Excel workbooks. Each new upload replaces the older file with the same name. | The Google Drive folder listed below |
| Streamlit Community Cloud | Hosts the dashboard that you open in your browser. It downloads the latest workbooks from Drive. | Your Streamlit dashboard app |

### How data travels

1. At a scheduled time, GitHub Actions starts the data-generation program.
2. The program creates the Excel workbooks.
3. The workbooks are sent to Google Drive using a small Google Apps Script connection.
4. Google Drive keeps the latest version of each workbook name. Older files with the same name are moved to Drive's trash.
5. When the dashboard session starts, Streamlit downloads the latest workbooks from Drive.
6. The dashboard reads those downloaded files and displays the analysis.

In short:

**GitHub Actions → Excel workbooks → Google Drive → Streamlit dashboard → You**

## 3. Important links and locations

- **This GitHub repository:** https://github.com/rahulshirke7951/stock-sector-dashboard-2
- **Google Drive data folder:** https://drive.google.com/drive/folders/1zALcsw03YlpXwVtFduPL_8QUySZMhC81
- **Google Apps Script:** https://script.google.com
- **Streamlit Community Cloud:** https://share.streamlit.io/

The previous repository, `stock-sector-dashboard`, is separate and has not been changed as part of this migration. Do not delete or clean it up until you have decided to do that separately.

## 4. Automatic schedule

The GitHub Actions workflow is configured to run three times each day:

| India time (IST) | Purpose |
|---|---|
| 11:00 AM | Generate and upload the latest workbooks |
| 2:00 PM | Generate and upload the latest workbooks |
| 7:00 PM | Generate and upload the latest workbooks |

The schedule is controlled by this file:

`.github/workflows/run-engine.yml`

You normally do not need to edit this file. The times are written in UTC in GitHub's schedule settings, with comments showing the corresponding India time.

You can also start a run manually:
1. Open this repository on GitHub.
2. Select **Actions**.
3. Select **Run Stock Dashboard Engine**.
4. Click **Run workflow** and confirm.

After starting it, open the run and wait for it to finish. A green tick and a successful result mean the run completed. A red cross means it failed and needs investigation.

## 5. How to use and refresh the dashboard

- Open the Streamlit dashboard as usual.
- The dashboard downloads the latest Drive workbooks when a new browser session starts.
- To get the latest files without waiting for a new session, click **Refresh Price Data** in the dashboard sidebar.
- The dashboard clears its saved calculation cache after a successful refresh so it can read the newly downloaded workbooks.

### What does “Last Sync” mean?

The **Last Sync** timestamp now means the time this dashboard session most recently completed a successful download from Google Drive. It is displayed in India time (IST).

It does not mean the time the data-generation workflow last ran. A workflow can upload new files to Drive while an already-open dashboard session continues showing its previous downloaded copy. Click **Refresh Price Data** to download the new files.

If the dashboard has not connected to Drive in the current session, the timestamp will say **Drive not connected**.

## 6. How to check whether everything is working

When a scheduled run happens, use these checks:

1. **Check GitHub Actions:** Open the latest run. It should finish successfully with a green tick.
2. **Check Google Drive:** Open the Drive folder. The expected Excel workbook names should be present. Their modified times should reflect the latest upload.
3. **Check the dashboard:** Click **Refresh Price Data**. Confirm the dashboard opens and the Last Sync timestamp changes to the current India time.
4. **Check the information:** Confirm the displayed date range and trading-day count look reasonable.

A successful GitHub run confirms that workbook generation and upload completed. A successful dashboard refresh confirms that the dashboard could download the files. These are two separate checks.

## 7. If something stops working – a simple checklist

### A. GitHub Actions run shows a red cross

1. Open GitHub → this repository → **Actions**.
2. Open the failed run.
3. Select the failed step and read the last few error messages.
4. If the message mentions an unauthorised request, check that the GitHub secrets `APPS_SCRIPT_URL` and `APPS_SCRIPT_TOKEN` are correct.
5. If the message mentions Google Drive or a file upload, check that the Apps Script deployment is still available and that the Google account still has access to the Drive folder.
6. Run the workflow manually once after correcting the issue.

Do not paste secret values or access tokens into an issue, email, screenshot, or chat.

### B. Excel files are missing or not updating in Google Drive

1. First check whether the latest GitHub Actions run succeeded.
2. Open the correct Drive folder and check the workbook names and modified times.
3. If the run failed, fix that issue before expecting new files in Drive.
4. If the run succeeded but files are not visible, check the Apps Script deployment and the Drive folder access.

### C. Dashboard does not load, or shows old information

1. Click **Refresh Price Data** once and wait for it to finish.
2. Check that the Last Sync time changes.
3. If refresh reports an error, check that the Streamlit app still has both required secrets.
4. Check that the Apps Script web app URL and token match the values used in GitHub.
5. If the dashboard still fails, check the Streamlit app logs for the error message.

If you change Streamlit secrets, save them and restart or reload the app so the new settings are picked up.

### D. The dashboard says Drive is not connected

The dashboard needs two private settings to connect:
- `APPS_SCRIPT_URL`: the Google Apps Script web app address ending in `/exec`.
- `APPS_SCRIPT_TOKEN`: the private access token created by the Apps Script setup.

Both must be present in Streamlit Community Cloud secrets. The same pair must also be present in GitHub repository Actions secrets for scheduled uploads.

## 8. Important settings – keep these safe

The following are connection settings. They are not ordinary dashboard preferences.

| Setting | Where it is stored | What to remember |
|---|---|---|
| `APPS_SCRIPT_URL` | GitHub Actions secrets and Streamlit secrets | Use the deployed web app URL ending in `/exec`. Use the same URL in both places. |
| `APPS_SCRIPT_TOKEN` | GitHub Actions secrets, Streamlit secrets and Apps Script Script Properties | It is private. Use the same token in all three places. Never publish it. |
| Drive folder ID | Apps Script Script Properties and this repository's configuration | It identifies the folder where the workbooks are stored. |

The Apps Script project is the bridge between the programs and your Drive folder. It runs under the Google account used when it was set up.

**Security reminder:** The Apps Script deployment is accessible over the web, but requests are checked against the private token. Keep that token secret. If you believe it has been exposed, replace it in Apps Script and update both GitHub and Streamlit secrets to match.

## 9. Rules to avoid breaking the setup

- Do not upload unrelated files into the Drive data folder. It is intended for this dashboard's Excel workbooks.
- Do not rename workbook files in Drive unless the dashboard program is also updated to expect the new names.
- Do not manually edit generated workbooks in Drive as a permanent fix. The next scheduled run can replace them.
- Do not delete the Excel workbooks from Drive unless you intend to remove them from the dashboard.
- Do not remove or rename `APPS_SCRIPT_URL` or `APPS_SCRIPT_TOKEN` in GitHub or Streamlit settings.
- Do not add generated Excel workbooks back to GitHub. The `.gitignore` file excludes `dashboards/*.xlsx` for this reason.
- Keep the `dashboards` folder in the repository. Its small `.gitkeep` file ensures the folder exists; it is not an Excel data file.
- Make one change at a time. After a change, run the workflow manually and refresh the dashboard to test it.
- Do not change the old repository as part of normal maintenance of this new setup.

## 10. What can be changed safely?

| Change | Guidance |
|---|---|
| Dashboard wording, labels or visual appearance | Can be changed in `dashboard.py`; test the dashboard after the change. |
| Data-generation rules or workbook contents | Requires care in `engine.py`; run the workflow manually and inspect the output. |
| Automatic run times | Change `.github/workflows/run-engine.yml`; remember GitHub schedule times are in UTC. |
| Drive folder | Requires coordinated changes to Apps Script settings and configuration. Do not change only one place. |
| Apps Script URL or access token | Update Apps Script, GitHub secrets and Streamlit secrets together. |
| Excel workbook names | Check the dashboard's file-selection and data-loading logic before renaming. |

If you are unsure, do not guess at a setting. First note what is not working and the exact error message, without sharing any secret values.

## 11. Current operating position

- The new repository is the active repository for this dashboard.
- Google Drive is the main storage location for generated Excel workbooks.
- The manual GitHub Actions test completed successfully and the workbooks appeared in Drive.
- The dashboard is operational and its manual refresh has been confirmed.
- The automatic schedule is enabled. Its next scheduled run still needs to be checked end-to-end.
- The previous repository has not been cleaned up and should be left alone for now.

**The normal daily routine should be simple:** the scheduled workflow generates and uploads the workbooks; the dashboard downloads them when a session starts; use **Refresh Price Data** whenever you want to pull the newest Drive files into an already-open session.
