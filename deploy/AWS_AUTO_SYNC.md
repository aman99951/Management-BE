# AWS automatic Fathom sync

The backend runs on the AWS host. Install the long-running task worker there so
webhook jobs that exceed the inline request budget continue until task and
backlog generation finishes:

```bash
cd ~/managepro/Management-BE
sudo cp deploy/management-task-worker.service /etc/systemd/system/management-task-worker.service
sudo systemctl daemon-reload
sudo systemctl enable --now management-task-worker
sudo systemctl status --no-pager management-task-worker
```

In the backend `.env`, configure the OpenRouter model in the environment file:

```dotenv
OPENROUTER_MODEL=openrouter/free
```

After updating the backend, restart both services:

```bash
sudo systemctl restart ad-generator management-task-worker
sudo systemctl status --no-pager ad-generator management-task-worker
```
