# GeoIoT Django Localhost Project

This is a Django localhost project for browsing GeoIoT ontology documentation before online deployment.

## Run locally

From project root:

1. Install dependencies:
   "/Users/rayis/Downloads/PhD_Thesis___Rayis (1)/.venv/bin/python" -m pip install -r geoiot_django/requirements.txt

2. Run server:
   "/Users/rayis/Downloads/PhD_Thesis___Rayis (1)/.venv/bin/python" geoiot_django/manage.py runserver

3. Open:
   http://127.0.0.1:8000/ontology/

## Endpoints

- /ontology/ : human-readable ontology pages
- /ontology/<slug>/ : per-term page
- /ontology/terms.json : machine-readable catalog
- /ontology/ontology.ttl : merged ontology graph

## Later move to geoiot.org

- Set DEBUG=False in settings
- Update ALLOWED_HOSTS in geoiot_django/geoiot_site/settings.py
- Configure reverse proxy/domain to geoiot.org

## Deploy to Google Cloud Run

1. Set your Google Cloud project:
   gcloud config set project YOUR_PROJECT_ID

2. Deploy container from source:
   gcloud run deploy geoiot-ontology-site \
     --source . \
     --region europe-west2 \
     --allow-unauthenticated \
     --set-env-vars DJANGO_SECRET_KEY=REPLACE_ME,DJANGO_DEBUG=False,DJANGO_ALLOWED_HOSTS=localhost

3. Map your custom domain:
   - Cloud Run -> Service -> Custom domains
   - Add geoiot.org and/or www.geoiot.org
   - Add DNS records in Namecheap exactly as shown by Google

## Push to a new GitHub repository

Initialize and push this folder only:

git init
git add .
git commit -m "Initial GeoIoT Django ontology site"
git branch -M main
git remote add origin https://github.com/Abdelrhman-Rayis/REPO_NAME.git
git push -u origin main
