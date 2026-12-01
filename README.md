# ImpactDesk — NGO Impact Tracker

A beginner-friendly Flask + SQLite web app for small NGOs to record activities, volunteer participation, beneficiaries reached and volunteer hours.

## Features
- Overview dashboard with impact totals
- Add and delete activity records
- Volunteer directory
- Category-wise impact summary
- Export activity records as CSV
- Responsive desktop/mobile layout

## Run locally
1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. (Recommended) Create a virtual environment.
4. Install dependencies: `pip install -r requirements.txt`
5. Start: `python app.py`
6. Open `http://127.0.0.1:5000`

The SQLite database (`impactdesk.db`) is created automatically.

## Privacy and safety
This is a local learning MVP. It has no login or user permissions. Do not deploy publicly or enter real personal/sensitive information until authentication, access controls, secure hosting, backups and privacy practices are added. Use test data while developing. Store beneficiary counts only in aggregate; do not store children's names, addresses, phone numbers, health details or photos. Get permission before recording volunteer contact information or publishing NGO data.

Ask an authorised NGO representative to review the fields and reporting definitions before piloting. Count beneficiaries consistently and avoid double-counting where possible.

## Suggested next steps
- Admin login and permissions
- Edit activity records
- Monthly PDF reports
- Search and filters
- Backups and audit log
- Multi-user support
