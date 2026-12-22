docker build -t tg-bot .
docker run --env-file .env -d --name tg-bot tg-bot