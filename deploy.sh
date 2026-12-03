#!/usr/bin/env bash
# Deploys public/ to https://guzerchuk.site/demo/youfix/
# Uses the shared ../deploy.sh when this repo sits inside ~/Desktop/lead-demos.
set -euo pipefail
cd "$(dirname "$0")"
[[ -x ../deploy.sh ]] && exec ../deploy.sh youfix "$@"
rsync -az --delete --exclude '.DS_Store' public/ root@217.77.1.166:/var/www/lead-demos/youfix/
ssh root@217.77.1.166 'chown -R www-data:www-data /var/www/lead-demos/youfix'
echo "Deployed: https://guzerchuk.site/demo/youfix/"
