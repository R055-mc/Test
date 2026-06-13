#!/usr/bin/env python3
"""Fetch AccuWeather 12-hour hourly forecast for Stewarton, Scotland and email it."""

import os
import smtplib
import sys
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import requests

ACCUWEATHER_BASE = "http://dataservice.accuweather.com"
LOCATION_QUERY = "Stewarton"
LOCATION_COUNTRY = "GB"
RECIPIENT = "ross.mccormack@googlemail.com"

# AccuWeather icon number -> emoji
WEATHER_ICONS = {
    1: "☀️",  2: "☀️",  3: "⛅",  4: "⛅",  5: "⛅",
    6: "🌥️", 7: "☁️",  8: "☁️",
    11: "🌫️",
    12: "🌦️", 13: "🌦️", 14: "🌦️",
    15: "⛈️", 16: "⛈️", 17: "⛈️",
    18: "🌧️",
    19: "🌨️", 20: "🌨️", 21: "🌨️",
    22: "❄️",  23: "❄️",
    24: "🌧️", 25: "🌧️", 26: "🌧️", 29: "🌧️",
    30: "🌡️", 31: "❄️",  32: "💨",
    33: "🌙",  34: "🌙",  35: "⛅", 36: "⛅", 37: "⛅",
    38: "☁️",
    39: "🌦️", 40: "🌦️",
    41: "⛈️", 42: "⛈️",
    43: "🌨️", 44: "🌨️",
}


def get_location_key(api_key: str) -> tuple[str, str]:
    """Return (location_key, display_name) for Stewarton, Scotland."""
    url = f"{ACCUWEATHER_BASE}/locations/v1/cities/search"
    resp = requests.get(
        url,
        params={"apikey": api_key, "q": LOCATION_QUERY, "details": "false"},
        timeout=10,
    )
    resp.raise_for_status()
    results = resp.json()
    if not results:
        raise ValueError(f"No AccuWeather location found for: {LOCATION_QUERY}")
    for r in results:
        if r.get("Country", {}).get("ID") == LOCATION_COUNTRY:
            name = f"{r['EnglishName']}, {r.get('AdministrativeArea', {}).get('EnglishName', 'Scotland')}"
            return r["Key"], name
    r = results[0]
    return r["Key"], r["EnglishName"]


def get_hourly_forecast(api_key: str, location_key: str) -> list:
    url = f"{ACCUWEATHER_BASE}/forecasts/v1/hourly/12hour/{location_key}"
    resp = requests.get(
        url,
        params={"apikey": api_key, "details": "true", "metric": "true"},
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json()


def build_html(hours: list, location_name: str) -> str:
    today = datetime.now().strftime("%A %d %B %Y")

    rows = []
    for i, h in enumerate(hours):
        dt = datetime.fromisoformat(h["DateTime"].replace("Z", "+00:00"))
        icon = WEATHER_ICONS.get(h["WeatherIcon"], "🌡️")
        temp = h["Temperature"]["Value"]
        feels = h["RealFeelTemperature"]["Value"]
        precip_prob = h.get("PrecipitationProbability", 0)
        rain_mm = h.get("Rain", {}).get("Value") or 0.0
        snow_cm = h.get("Snow", {}).get("Value") or 0.0
        precip_str = f"{rain_mm:.1f} mm" if rain_mm else (f"{snow_cm:.1f} cm ❄️" if snow_cm else "—")
        wind_speed = h["Wind"]["Speed"]["Value"]
        wind_dir = h["Wind"]["Direction"]["Localized"]
        wind_gust = h.get("WindGust", {}).get("Speed", {}).get("Value")
        gust_str = f" (gust {wind_gust:.0f})" if wind_gust else ""
        uv = h.get("UVIndex", 0)
        desc = h["IconPhrase"]
        row_bg = "#f5f8ff" if i % 2 == 0 else "#ffffff"

        rows.append(f"""
        <tr style="background:{row_bg}">
          <td style="padding:9px 14px;font-weight:700;white-space:nowrap">{dt.strftime('%H:%M')}</td>
          <td style="padding:9px 14px">{icon}&nbsp;{desc}</td>
          <td style="padding:9px 14px;text-align:center"><strong>{temp:.0f}°C</strong></td>
          <td style="padding:9px 14px;text-align:center">{feels:.0f}°C</td>
          <td style="padding:9px 14px;text-align:center">{precip_prob}%</td>
          <td style="padding:9px 14px;text-align:center">{precip_str}</td>
          <td style="padding:9px 14px;text-align:center;white-space:nowrap">{wind_speed:.0f} km/h {wind_dir}{gust_str}</td>
          <td style="padding:9px 14px;text-align:center">{uv}</td>
        </tr>""")

    rows_html = "\n".join(rows)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>Stewarton Weather</title>
</head>
<body style="font-family:Arial,Helvetica,sans-serif;max-width:820px;margin:0 auto;padding:24px;color:#222;background:#fff">
  <h2 style="margin:0 0 4px;color:#1a56db">{location_name} — Hourly Weather Forecast</h2>
  <p style="margin:0 0 20px;color:#666;font-size:14px">{today} &middot; Source: AccuWeather (next 12 hours)</p>

  <table style="width:100%;border-collapse:collapse;font-size:14px;box-shadow:0 1px 4px rgba(0,0,0,.1)">
    <thead>
      <tr style="background:#1a56db;color:#fff">
        <th style="padding:10px 14px;text-align:left">Time</th>
        <th style="padding:10px 14px;text-align:left">Conditions</th>
        <th style="padding:10px 14px">Temp</th>
        <th style="padding:10px 14px">Feels&nbsp;Like</th>
        <th style="padding:10px 14px">Rain&nbsp;%</th>
        <th style="padding:10px 14px">Precip</th>
        <th style="padding:10px 14px">Wind</th>
        <th style="padding:10px 14px">UV</th>
      </tr>
    </thead>
    <tbody>
      {rows_html}
    </tbody>
  </table>

  <p style="margin-top:20px;font-size:12px;color:#999">
    Sent automatically every morning via GitHub Actions.<br>
    Forecast covers the next 12 hours (AccuWeather free tier limit).
  </p>
</body>
</html>"""


def send_email(html: str, gmail_user: str, gmail_password: str) -> None:
    today = datetime.now().strftime("%a %d %b %Y")
    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"Stewarton Weather — {today}"
    msg["From"] = gmail_user
    msg["To"] = RECIPIENT
    msg.attach(MIMEText(html, "html", "utf-8"))

    with smtplib.SMTP("smtp.gmail.com", 587) as server:
        server.ehlo()
        server.starttls()
        server.login(gmail_user, gmail_password)
        server.sendmail(gmail_user, RECIPIENT, msg.as_string())

    print(f"Email sent to {RECIPIENT}")


def main() -> None:
    api_key = os.environ.get("ACCUWEATHER_API_KEY", "")
    gmail_user = os.environ.get("GMAIL_USER", "")
    gmail_password = os.environ.get("GMAIL_APP_PASSWORD", "")

    missing = [k for k, v in {
        "ACCUWEATHER_API_KEY": api_key,
        "GMAIL_USER": gmail_user,
        "GMAIL_APP_PASSWORD": gmail_password,
    }.items() if not v]

    if missing:
        print(f"ERROR: Missing environment variables: {', '.join(missing)}", file=sys.stderr)
        sys.exit(1)

    location_key, location_name = get_location_key(api_key)
    print(f"Location: {location_name} (key: {location_key})")

    hours = get_hourly_forecast(api_key, location_key)
    print(f"Fetched {len(hours)} hourly forecasts")

    html = build_html(hours, location_name)
    send_email(html, gmail_user, gmail_password)


if __name__ == "__main__":
    main()
