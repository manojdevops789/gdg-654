# Stock Aura Deployment Checklist

Follow these exact steps to go live.

## Phase 1: Go Online (Backend & Web)

1.  [ ] **Push to GitHub**
    *   Create a repository on GitHub.
    *   Run in terminal:
        ```bash
        git init
        git add .
        git commit -m "Ready for deploy"
        git branch -M main
        git remote add origin <your-repo-url>
        git push -u origin main
        ```

2.  [ ] **Deploy Backend (Render)**
    *   Go to Render.com -> New Web Service.
    *   Connect your Repo.
    *   **Root Directory**: `backend`
    *   **Env Vars**: Add `MONGODB_URI` and `GOOGLE_API_KEY`.
    *   **Wait**: Wait for it to say "Live". Copy the URL (e.g., `https://stock-aura.onrender.com`).

3.  [ ] **Deploy Web Portal (Vercel)**
    *   Go to Vercel.com -> Add New Project.
    *   Connect Repo.
    *   **Root Directory**: `web_portal`
    *   **Env Vars**:
        *   `NEXT_PUBLIC_API_URL` = (Paste Render URL)
        *   `NEXTAUTH_SECRET` = (Random string)
        *   `NEXTAUTH_URL` = (Your Vercel URL, can add later)
    *   **Deploy**.

## Phase 2: Build Desktop App

4.  [ ] **Configure Prod URL**
    *   Open your local `.env` file.
    *   Add/Update: `BACKEND_URL=https://stock-aura.onrender.com` (Use your actual Render URL).

5.  [ ] **Build EXE**
    *   Run: `python build.py`

6.  [ ] **Distribute**
    *   Share the `StockAura.exe` from the `dist` folder!
