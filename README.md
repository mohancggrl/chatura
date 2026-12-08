# Chathura Kadapa - The Real Travel Adventure (v2)

    pip install -r requirements.txt
    streamlit run app.py

- Admin dashboard:  http://localhost:8501/?admin=1
  Set a password first:  export CK_ADMIN_PASSWORD="your-secret"
  (or add  admin_password = "your-secret"  to .streamlit/secrets.toml)
- Logo files: assets/logo_mark.svg (icon), assets/logo_full.svg, assets/logo_full_white.svg
- Edit contact details, places, packages and prices in the CONFIG / DATA sections at the top of app.py.
- Bookings and messages are saved to data/*.csv. Replace save_row() with a DB insert when you migrate.
