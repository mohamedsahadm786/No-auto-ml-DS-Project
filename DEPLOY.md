# Deploying the Decision Intelligence Platform on AWS (free plan)

One small EC2 server runs everything in one Docker container on port 80: the React
app (built at image build time) and the FastAPI pipeline that serves it.

| Piece | Where |
|---|---|
| React app + FastAPI + ML pipeline | Docker container `decision-platform` (image built from `Dockerfile`) |
| Server | EC2 `t3.small` (2 vCPU, 2 GB + 2 GB swap), Amazon Linux 2023, 20 GB disk |
| Address | Elastic IP (stays the same after stop/start) |
| Business summary | GPT-4o-mini via OpenAI or OpenRouter (optional) |

## Steps

1. **AWS CloudShell** (region selector top right, e.g. Europe (Stockholm)):

   ```bash
   curl -fsSL https://raw.githubusercontent.com/mohamedsahadm786/No-auto-ml-DS-Project/aws-redeploy/deploy/aws_setup.sh -o aws_setup.sh && bash aws_setup.sh
   ```

   It creates the security group (port 80), the Elastic IP and the instance
   (`decision-platform-server`). On first boot the server installs Docker, clones
   this branch, builds the image, runs the pipeline once on the sample data and
   starts the app. The script waits until the site answers (usually 8-12 minutes).

   Accounts on AWS's "projects" sign-up are locked to one region; the default is
   `eu-north-1`. Use `REGION=... bash aws_setup.sh` otherwise.

2. **Optional, AI-written summaries:** EC2 → Instances → decision-platform-server →
   Connect → EC2 Instance Connect → Connect, then:

   ```bash
   sudo bash /opt/decision-platform/deploy/server_deploy.sh --set-key
   ```

   Paste an OpenAI (`sk-...`) or OpenRouter (`sk-or-...`) key; it is tested before
   it is saved (in `/opt/decision-platform/.env`, readable by root only). Without a
   key the summary is written from the numbers.

3. Open `http://<elastic-ip>/` and press **Credit risk sample** or **Fraud sample**.

## Day-to-day (on the server)

| Task | Command |
|---|---|
| Logs | `sudo docker logs -f decision-platform` |
| Pull new code + redeploy | `sudo bash /opt/decision-platform/deploy/server_deploy.sh --update` |
| Add / change / remove the AI key | `sudo bash /opt/decision-platform/deploy/server_deploy.sh --set-key` |
| First-boot log | `sudo tail -40 /var/log/decision-platform-bootstrap.log` |

Stop the instance from the EC2 console when you're not demoing; Start brings the
app back on the same address after ~2 minutes.

**Delete everything:**

```bash
curl -fsSL https://raw.githubusercontent.com/mohamedsahadm786/No-auto-ml-DS-Project/aws-redeploy/deploy/aws_teardown.sh -o aws_teardown.sh && bash aws_teardown.sh
```

## Run locally

```bash
pip install -r requirements.txt
uvicorn api:app --port 8000          # API (and the built app, if frontend/dist exists)
cd frontend && npm ci && npm run dev  # React dev server on :5173, proxies /api to :8000
```

## Limits (demo server)

CSV or Excel up to 50 MB and 200,000 rows; one pipeline runs at a time.
