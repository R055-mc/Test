# Stewarton Daily Weather Email

Sends an hourly weather forecast for Stewarton, Scotland to **ross.mccormack@googlemail.com** every morning at 7:00 AM UTC (8 AM BST in summer) via GitHub Actions.

## Setup — one-time steps

### 1. Get a free AccuWeather API key

1. Go to [developer.accuweather.com](https://developer.accuweather.com) and create a free account.
2. Under **My Apps**, click **Add a new App**.
3. Fill in the form (any app name, choose **Limited Trial** / free tier).
4. Copy the generated **API Key**.

> The free tier allows 50 API calls/day, which is more than enough for one daily email.

---

### 2. Create a Gmail App Password

Regular Gmail passwords don't work with SMTP — you need an **App Password**.

1. Go to your Google Account → **Security**.
2. Under **How you sign in to Google**, enable **2-Step Verification** (required).
3. Search for **App Passwords** (or go to [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords)).
4. Create a new App Password — name it anything (e.g. `Weather Email`).
5. Copy the 16-character password shown.

---

### 3. Add GitHub repository secrets

In the GitHub repository go to **Settings → Secrets and variables → Actions → New repository secret** and add these three secrets:

| Secret name | Value |
|---|---|
| `ACCUWEATHER_API_KEY` | The key from step 1 |
| `GMAIL_USER` | Your Gmail address (the *sender*, e.g. `yourname@gmail.com`) |
| `GMAIL_APP_PASSWORD` | The 16-character App Password from step 2 |

---

### 4. Enable GitHub Actions (if needed)

Go to the **Actions** tab in the repository and click **Enable workflows** if prompted.

---

## Manual test run

After adding secrets, trigger a test run from **Actions → Daily Stewarton Weather Email → Run workflow**.

## Files

| File | Purpose |
|---|---|
| `weather_email.py` | Fetches 12-hour hourly forecast and sends the email |
| `requirements.txt` | Python dependencies (`requests`) |
| `.github/workflows/daily_weather.yml` | Scheduled GitHub Actions workflow |
