# Hosting Smarak Haldar's Portfolio for Free on PythonAnywhere

Your Django project is pre-configured for **PythonAnywhere's Free Beginner Account** (`https://<username>.pythonanywhere.com`), including pre-compiled Tailwind CSS & Three.js/GSAP static bundles (`static/dist/`) so **no Node.js build step is needed on PythonAnywhere**.

---

## Step 1 — Create a Free PythonAnywhere Account
1. Go to [https://www.pythonanywhere.com](https://www.pythonanywhere.com) and sign up for a **Beginner (Free)** account.
2. Note your exact username (for example: `smarakhaldar`). Your live URL will be `https://smarakhaldar.pythonanywhere.com`.

---

## Step 2 — Upload the Project (Choose Option A or Option B)

### Option A: Upload the Ready-Made Zip Bundle (Fastest, No GitHub Needed)
1. On your Windows PC, locate the pre-built deployment bundle:
   `D:\Projects\smarak-haldar-portfolio\deploy\smarak-portfolio-pythonanywhere.zip`
2. In PythonAnywhere, click **Files** -> open `/home/<YOUR_USERNAME>/` -> click **Upload a file** and upload `smarak-portfolio-pythonanywhere.zip`.
3. Open a **Bash console** (from **Consoles -> Bash**) and unzip it:
   ```bash
   mkdir -p ~/smarak-haldar-portfolio
   unzip ~/smarak-portfolio-pythonanywhere.zip -d ~/smarak-haldar-portfolio
   cd ~/smarak-haldar-portfolio
   ```

### Option B: Clone from GitHub
1. Push `D:\Projects\smarak-haldar-portfolio` to a GitHub repository (`static/dist/` is tracked, while `.env`, `db.sqlite3`, and `node_modules/` are ignored).
2. In a PythonAnywhere **Bash console**:
   ```bash
   git clone https://github.com/<YOUR_GH_USER>/<YOUR_REPO>.git ~/smarak-haldar-portfolio
   cd ~/smarak-haldar-portfolio
   ```

---

## Step 3 — Create Virtual Environment & Install Dependencies
In the PythonAnywhere **Bash console**:
```bash
cd ~/smarak-haldar-portfolio
python3.12 -m venv ~/.virtualenvs/portfolio
source ~/.virtualenvs/portfolio/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```
*(If `python3.12` is unavailable on your PythonAnywhere system image, use `python3.10 -m venv ~/.virtualenvs/portfolio` — Django 4.2 supports Python 3.8–3.12.)*

---

## Step 4 — Create Production `.env` With Your Secret Admin URL
Generate a unique `DJANGO_SECRET_KEY` and secret `ADMIN_URL_PATH` right inside your PythonAnywhere Bash console (replace `YOUR_USERNAME` with your PythonAnywhere username):
```bash
python -c "import secrets; k=secrets.token_urlsafe(48); a='aethereal-cmd-'+secrets.token_hex(8)+'/'; print(f'DJANGO_SECRET_KEY={k}\nDJANGO_DEBUG=False\nDJANGO_ALLOWED_HOSTS=YOUR_USERNAME.pythonanywhere.com\nDJANGO_CSRF_TRUSTED_ORIGINS=https://YOUR_USERNAME.pythonanywhere.com\nADMIN_URL_PATH={a}')" > .env
cat .env
```
**Save the `ADMIN_URL_PATH` printed above!** That is your private Django Super Admin URL (`https://YOUR_USERNAME.pythonanywhere.com/<ADMIN_URL_PATH>`).

---

## Step 5 — Migrate Database, Seed Content, Collect Static Files & Create Superuser
Still inside the activated virtualenv in `~/smarak-haldar-portfolio`:
```bash
python manage.py migrate
python manage.py seed_portfolio
python manage.py collectstatic --noinput
python manage.py createsuperuser
python manage.py show_admin_url
```

---

## Step 6 — Configure the PythonAnywhere Web App
1. Open the **Web** tab in PythonAnywhere -> click **Add a new web app**.
2. Choose **Manual configuration** (do **NOT** choose "Django", because you already have your own project) -> select **Python 3.12** (matching the virtualenv you created in Step 3).
3. Under **Code**:
   - **Source code**: `/home/YOUR_USERNAME/smarak-haldar-portfolio`
   - **Working directory**: `/home/YOUR_USERNAME/smarak-haldar-portfolio`
   - Click the **WSGI configuration file** link (`/var/www/YOUR_USERNAME_pythonanywhere_com_wsgi.py`), delete its template contents, paste the contents of `deploy/pythonanywhere_wsgi.py` (with `YOUR_USERNAME` replaced), and click **Save**.
4. Under **Virtualenv**:
   - Enter `/home/YOUR_USERNAME/.virtualenvs/portfolio`
5. Under **Static files** (add **both** rows so CSS/JS and uploaded Admin images serve cleanly):
   | URL | Directory |
   |---|---|
   | `/static/` | `/home/YOUR_USERNAME/smarak-haldar-portfolio/staticfiles` |
   | `/media/` | `/home/YOUR_USERNAME/smarak-haldar-portfolio/media` |
6. Under **Security**:
   - Enable **Force HTTPS** (`Enabled`).
7. Scroll to the top of the **Web** tab and click the green **Reload YOUR_USERNAME.pythonanywhere.com** button!

---

## Step 7 — Verify Live Site & Admin Panel
- **Public Portfolio**: `https://YOUR_USERNAME.pythonanywhere.com/`
- **Shielded 404 Check**: `https://YOUR_USERNAME.pythonanywhere.com/admin/` -> returns `404 · Coordinate Not Found`
- **Secret Django Super Admin**: `https://YOUR_USERNAME.pythonanywhere.com/<your-ADMIN_URL_PATH>`

### Free Tier Maintenance Tip
PythonAnywhere free apps require clicking **"Run until 3 months from today"** once every 3 months in the **Web** tab to keep the domain active for free.
