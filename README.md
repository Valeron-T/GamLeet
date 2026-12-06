# 🎲 GamLeet — Automated Accountability via Financial Pain

**GamLeet** is a self-hosted FastAPI application that automates discipline by linking your LeetCode consistency to your Zerodha brokerage account.

**The Loop is Simple:**
1. **Code**: Solve 3 daily problems (Easy/Medium/Hard).
2. **Streak**: Maintain your streak to earn `GamCoins` & XP.
3. **Fail**: Skip a day? GamLeet executes a **market buy order** for a random, volatile stock. 
4. **Suffer**: Watch your portfolio confusingly accumulate random assets.

---

## 💡 Why?

Willpower is finite. Loss aversion is biological.
GamLeet weaponizes your greed against your laziness.

---

## 🧠 Core Features

- **⏱️ Daily Tracking**: automatically pulls your daily submission stats from LeetCode.
- **💸 Automated Penalties**: Integrated with **Zerodha Kite Connect** to execute real trades on failure.
- **🛡️ Power-up System**: Buy `Streak Freezes` and `Penalty Shields` using in-app currency earned from consistency.
- **🚶 First-Time Walkthrough**: Backend support for tracking user onboarding status.
- **📧 Shame Notifications**: Emails via Resend to let you know exactly what you bought and why.
- **🔒 Secure Session Management**: Custom session-based auth with secure cookies.

---

## 🛠️ Tech Stack

- **Framework**: Python (FastAPI)
- **Database**: PostgreSQL (via SQLAlchemy)
- **Caching**: Redis (for session & stat caching)
- **Broker Integration**: Zerodha Kite Connect API
- **Email**: Resend API
- **Frontend**: React + TypeScript SPA — [GamLeet-UI](https://github.com/Valeron-T/GamLeet-UI)

---

## 📸 Screenshots

<!-- TODO: replace these placeholder paths with real screenshots -->
| Dashboard | Daily Problems | Leaderboard |
| --- | --- | --- |
| ![Dashboard](docs/screenshots/dashboard.png) | ![Daily problems](docs/screenshots/problems.png) | ![Leaderboard](docs/screenshots/leaderboard.png) |

Live at [gamleet.valeron.me](https://gamleet.valeron.me) (sign in with Google).

---

## 🏗️ Architecture

```mermaid
flowchart LR
    UI["React + TS SPA<br/>gamleet.valeron.me"] -->|HTTPS| T["Traefik<br/>TLS (Let's Encrypt)"]
    T --> API["FastAPI backend<br/>gamleet-api.valeron.me"]
    API --> PG[("PostgreSQL")]
    API --> RD[("Redis")]
    API --> LC["LeetCode GraphQL API"]
    API --> KITE["Zerodha Kite Connect<br/>(real orders)"]
    API --> MAIL["Resend<br/>(penalty &amp; nudge emails)"]
    CI["GitHub Actions"] -->|"arm64 image on push to main"| GHCR["GHCR"]
    GHCR -->|"docker compose pull"| VPS["Single VPS"]
```

---

## 🚀 Running in Production

Self-hosted on a single small VPS:

- **Reverse proxy**: Traefik terminates TLS (Let's Encrypt) and routes `gamleet-api.valeron.me` to the API container over a shared external Docker network.
- **CI/CD**: GitHub Actions runs the test suite, then builds and pushes a linux/arm64 image to GHCR on every push to `main`; the VPS updates with `docker compose pull && docker compose up -d`.
- **Resource limits**: every service is memory-capped (`api` 192m, `postgres` 128m, `redis` 48m) and health-checked; Postgres is tuned for low RAM (`shared_buffers=32MB`, `work_mem=2MB`, `max_connections=20`).
- **Secrets**: Zerodha credentials and access tokens are Fernet-encrypted at rest; session tokens are stored as SHA-256 hashes and expire server-side.

---

## ✅ Testing

```bash
pip install -r requirements.txt pytest
pytest -q
```

The suite covers the reward/penalty core (curated-problem rewards, the daily-problem bonus, streak and life-refill logic, every penalty mode, and streak freezes) with all LeetCode/Zerodha network helpers mocked.

---

## ⚙️ Setup

1. **Clone the repo**  
   ```bash
   git clone https://github.com/valeron-t/gamleet.git
   cd GamLeet
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables (`.env`)**
   ```env
   # Database & Redis
   SQLALCHEMY_DATABASE_URL="postgresql+psycopg2://user:pass@host:5432/db"
   REDIS_CONN_STRING="redis://user:pass@host:port"

   # Zerodha Credentials
   ZERODHA_API_KEY="your_api_key"
   ZERODHA_API_SECRET="your_api_secret"
   ZERODHA_ID="your_user_id"

   # Security
   ENCRYPTION_KEY="generated_key"
   GOOGLE_CLIENT_ID="your_google_client_id"
   ENVIRONMENT="development" # or production

   # Notifications
   RESEND_API_KEY="re_..."
   ```

4. **Run the Server**
   ```bash
   uvicorn main:app --reload
   ```

---

## 🔄 The Logic

- **Scheduler**: Runs daily at 3:30 PM IST (market close).
- **Check**: Did `user.problems_solved` increase by 3 today?
- **Result**:
    - **Yes**: Increment Streak, Award GamCoins, Grant XP.
    - **No**: Check for `Streak Freeze`. 
        - If available: Consume Freeze, maintain streak.
        - If none: **Reset Streak**, check for `Penalty Shield`.
            - If Shield available: Consume Shield, skip penalty.
            - If no Shield: **EXECUTE MARKET ORDER**.

---

## ⚠️ Disclaimer

**This software performs REAL FINANCIAL TRANSACTIONS.** 
It is designed to lose you money if you are lazy. Use at your own risk. The developers are not responsible for your financial ruin, though we might find it amusing.

---

### Built by @valerontoscano
