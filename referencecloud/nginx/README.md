# Production
- `cp nginx/production.conf /etc/nginx/sites-available/production.conf`
- `sudo chown root /etc/nginx/sites-available/production.conf`
- `sudo ln -s /etc/nginx/sites-available/production.conf /etc/nginx/sites-enabled`

# Staging
- `cp nginx/staging.conf /etc/nginx/sites-available/staging.conf`
- `sudo chown root /etc/nginx/sites-available/staging.conf`
- `sudo ln -s /etc/nginx/sites-available/staging.conf /etc/nginx/sites-enabled`
