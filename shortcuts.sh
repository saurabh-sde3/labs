alias lab='docker compose run --rm lab'
alias lab-web='docker compose run --rm -p 8000:8000 lab'
alias redis-cli='docker compose exec redis redis-cli'
alias psql='docker compose exec postgres psql -U postgres -d labs'
kafka() { docker compose exec kafka /opt/kafka/bin/$1.sh --bootstrap-server kafka:9092 "${@:2}"; }