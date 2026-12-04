#!/usr/bin/env bash
# =====================================================================
# Decision Intelligence Platform — SERVER DEPLOY. Runs on the EC2 instance
# made by deploy/aws_setup.sh (first boot runs it automatically).
#
#   sudo bash /opt/decision-platform/deploy/server_deploy.sh             build + (re)start
#   sudo bash /opt/decision-platform/deploy/server_deploy.sh --update    git pull first
#   sudo bash /opt/decision-platform/deploy/server_deploy.sh --set-key   add/change the AI key
#
# The app works without an AI key (the business summary is then written from
# the numbers); with an OpenAI (sk-...) or OpenRouter (sk-or-...) key the
# summary is written by GPT-4o-mini.
# =====================================================================
set -euo pipefail

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ENV_FILE="$APP_DIR/.env"
IMAGE="decision-platform:latest"
CONTAINER="decision-platform"

say()  { printf '\n\033[1;34m==> %s\033[0m\n' "$*"; }
ok()   { printf '    \033[32m✓\033[0m %s\n' "$*"; }
warn() { printf '    \033[33m!\033[0m %s\n' "$*"; }
die()  { printf '\n\033[31mERROR: %s\033[0m\n' "$*" >&2; exit 1; }

[ "$(id -u)" -eq 0 ] || die "Run with sudo: sudo bash $0 $*"
command -v docker >/dev/null || die "Docker is not installed (first-boot setup may still be running: sudo tail -f /var/log/decision-platform-bootstrap.log)"

UPDATE=false; SET_KEY=false
for arg in "$@"; do
  case "$arg" in
    --update) UPDATE=true ;;
    --set-key) SET_KEY=true ;;
    *) die "Unknown option: $arg (use --update or --set-key)" ;;
  esac
done

touch "$ENV_FILE"
chmod 600 "$ENV_FILE"

if $UPDATE; then
  say "Pulling the latest code"
  git config --global --add safe.directory "$APP_DIR"
  git -C "$APP_DIR" pull --ff-only
  ok "now at $(git -C "$APP_DIR" log -1 --format='%h %s')"
fi

if $UPDATE || ! docker image inspect "$IMAGE" >/dev/null 2>&1 || ! $SET_KEY; then
  say "Building the app image (5-8 minutes the first time)"
  docker build -t "$IMAGE" "$APP_DIR"
  ok "image built"
fi

if $SET_KEY; then
  say "AI key for the business summary"
  echo "    Paste an OpenAI key (sk-...) or OpenRouter key (sk-or-...). It won't be shown."
  echo "    Leave it empty and press Enter to remove the key."
  read -r -s -p "    Key: " KEY; echo
  if [ -z "$KEY" ]; then
    : > "$ENV_FILE"
    ok "key removed (summaries will be written from the numbers)"
  else
    printf 'OPENAI_API_KEY=%s\n' "$KEY" > "$ENV_FILE"
    echo "    testing the key..."
    if docker run --rm --env-file "$ENV_FILE" --entrypoint python "$IMAGE" \
         -c "from llm.client import call_gpt4; print('    reply:', call_gpt4('Reply with the single word OK')[:40])"; then
      ok "key works"
    else
      : > "$ENV_FILE"
      die "That key didn't work (see the error above); nothing was saved. Run --set-key again."
    fi
  fi
  unset KEY
fi

say "Checking the pipeline on the sample data"
docker run --rm --entrypoint python "$IMAGE" -c "
import os
os.environ.pop('OPENAI_API_KEY', None)
from app import run_pipeline
r = run_pipeline('frontend/dist/samples/german_credit_data.csv', 'Risk', 'binary', 'test', 5000, 1000, None, None, 'bad')
print(f'    credit sample: threshold {r[\"threshold\"]:.2f}, cost {r[\"expected_cost\"]:,.0f} vs {r[\"default_cost\"]:,.0f} at 0.5')
assert r['expected_cost'] <= r['default_cost']
" || die "The pipeline failed on the sample data (see above)."
ok "pipeline OK"

say "Starting the app on port 80"
docker rm -f "$CONTAINER" >/dev/null 2>&1 || true
docker run -d --name "$CONTAINER" --restart unless-stopped \
  -p 80:8000 --env-file "$ENV_FILE" --memory 1500m \
  "$IMAGE" >/dev/null

for _ in $(seq 1 30); do
  if curl -fsS -o /dev/null http://127.0.0.1/api/health; then break; fi
  sleep 2
done
HEALTH="$(curl -fsS http://127.0.0.1/api/health)" || {
  docker logs --tail 50 "$CONTAINER" >&2
  die "The app did not start (logs above)."
}
ok "app is up"
case "$HEALTH" in
  *'"llm":true'*) ok "AI summaries: on" ;;
  *) warn "AI summaries: off (add a key with: sudo bash $APP_DIR/deploy/server_deploy.sh --set-key)" ;;
esac
docker image prune -f >/dev/null 2>&1 || true

TOKEN="$(curl -fsS -X PUT http://169.254.169.254/latest/api/token -H 'X-aws-ec2-metadata-token-ttl-seconds: 60' 2>/dev/null || true)"
PUBLIC_IP="$(curl -fsS -H "X-aws-ec2-metadata-token: $TOKEN" http://169.254.169.254/latest/meta-data/public-ipv4 2>/dev/null || echo '<elastic-ip>')"

cat <<EOF

=====================================================================
 Decision Intelligence Platform is deployed:  http://${PUBLIC_IP}/
=====================================================================
 Logs        : sudo docker logs -f ${CONTAINER}
 Update code : sudo bash ${APP_DIR}/deploy/server_deploy.sh --update
 AI key      : sudo bash ${APP_DIR}/deploy/server_deploy.sh --set-key
=====================================================================
EOF
