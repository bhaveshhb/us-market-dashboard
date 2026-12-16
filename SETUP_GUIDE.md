# Step-by-Step Setup Guide (No Coding Required)

Follow these 4 simple steps once (~10 minutes total). After that, your dashboard link updates automatically every weekday after the US market closes and sends a push notification straight to your phone.

---

## Step 1: Create a Free GitHub Repository & Upload These Files
1. Go to [github.com](https://github.com) and sign in (or create a free account).
2. Click the **+** icon in the top-right corner and select **New repository**.
3. Name it `us-market-dashboard`, keep it **Public** (required for free GitHub Pages hosting), and click **Create repository**.
4. On the next screen, click **uploading an existing file**.
5. Drag and drop **all files and folders** from inside this ZIP (`index.html`, `scripts/`, and `.github/`) into the upload box, then click **Commit changes**.
   *(Tip: Make sure hidden folders like `.github` are visible when dragging, or upload `.github/workflows/daily_market_update.yml` via **Add file → Create new file**).*

---

## Step 2: Turn On Your Permanent Dashboard Link (GitHub Pages)
1. Inside your GitHub repository, click **Settings** (top tab) → **Pages** (left sidebar).
2. Under **Build and deployment → Source**, choose **Deploy from a branch**.
3. Under **Branch**, select **main** and **/ (root)**, then click **Save**.
4. Wait 1–2 minutes and refresh the page—your permanent live dashboard link will appear at the top:
   `https://<your-username>.github.io/us-market-dashboard/`

---

## Step 3: Set Up Instant Phone Push Notifications (Free via ntfy)
1. Download the free **ntfy** app on your phone ([iOS App Store](https://apps.apple.com/app/ntfy/id1625396347) or [Google Play Store](https://play.google.com/store/apps/details?id=io.heckel.ntfy)).
2. Open the app, tap **+**, and subscribe to a unique, private topic name (for example: `ravi-us-market-alerts-9821`).
3. Back in your GitHub repository, go to **Settings → Secrets and variables → Actions**.
4. Click **New repository secret**:
   - **Name:** `NTFY_TOPIC`
   - **Secret:** your exact topic name (e.g., `ravi-us-market-alerts-9821`)
5. Click **Add secret**.

---

## Step 4: Run Your First Live Data Update Right Now!
1. Click the **Actions** tab at the top of your GitHub repository.
2. On the left sidebar, click **Daily US Market Close Update & Push Notification**.
3. Click **Run workflow → Run workflow**.
4. Within ~60 seconds:
   - The script pulls the latest US market prices and updates your dashboard.
   - Your phone receives a push notification—tap it to open your live report anytime!
   - Every weekday going forward, this runs automatically at **4:45 PM ET (3:15 AM IST)** right after the US market closes.
