#!/bin/sh
# Update the site to the latest main. Run by GitHub Actions over SSH, see docs/deploy.md
# The Actions log is public: do not print .env or application logs here
set -eu

# A function, so the shell reads the whole script before git pull changes it
main() {
    cd "$(dirname "$0")/.."
    sh scripts/backup.sh
    git pull --ff-only
    docker compose up -d --build
    # nginx remembers the old address of web
    docker compose restart nginx
    docker image prune -f
}

main
exit
