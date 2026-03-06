# Google Cloud ADK Backend for Sidebar_Agent

This directory acts as the dedicated backend for your Chrome Extension `Sidebar_Agent`. It takes the real-time WebSocket connection from the Chrome extension, delegates the intelligence out to your Google Cloud ADK agent (`c_custom_agent`), and streams the resulting logic back.

## ☁️ How to Deploy on Google Cloud

👉💻 In the terminal, verify that you're already authenticated and that the project is set to your project ID using the following command:

```bash
gcloud auth list
```

👉💻 Clone the bootstrap project from GitHub:

```bash
git clone https://github.com/WeiL11/Sidebar_agent.git
cd Sidebar_agent/Sidebar_Agent_backend
```
*(Note: If you are already running this from that directory, you can skip the clone step).*

👉💻 Run the initialization script, this script will prompt you to enter your Google Cloud Project ID. And enter Google Cloud Project ID you found from the last step when prompted by the setup_venv.sh script.

```bash
chmod +x setup_venv.sh
./setup_venv.sh
```

👉💻 Enable the required Google Cloud APIs:

```bash
gcloud services enable  compute.googleapis.com \
                        artifactregistry.googleapis.com \
                        run.googleapis.com \
                        iam.googleapis.com \
                        aiplatform.googleapis.com \
                        cloudresourcemanager.googleapis.com
```

👉💻 Deploy your agent to Cloud Run:

```bash
gcloud run deploy adk-live-backend \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --port 8080
```

👉💻 Connect Sidebar_Agent

Once the deployment finishes, the terminal will give you a public URL (e.g., `https://adk-live-backend-XYZ123.run.app`).

1. Take that URL and change `https://` to `wss://` (e.g., `wss://adk-live-backend-XYZ123.run.app/ws`).
2. Open your `Sidebar_Agent` Chrome Extension options panel / Setup UI.
3. Paste that `wss://...` URL into the **Backend Setup** input field and click **Save**.

That's it! When you start your Chrome Extension chat, it will now hit your `c_custom_agent` running entirely in the cloud!
