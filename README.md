# Michael W. Smith
# CSC6304 Week 5 Project
## Movie Search App Migration (React + Vite + Tailwind + Flask JWT)

Frontend: https://project-week-5-33f156.gitlab.io/
Backend: https://michael-week5-server-bq2n3.sprites.app

## Which Framework I Chose and Why
I chose React with Vite simpley because it was used in the lab. TypeScript came along for the ride the the Vite installation. I learned React uses reusable components, Vite provides fast builds, and TypeScript improves reliability.

## Migration from Vanilla JavaScript
- Replaced manual DOM updates with React rendering
- Converted search UI into components
- Used state for token, search text, loading, and results
- Moved TMDB requests behind Flask backend
- Styled with Tailwind CSS
- Deployed frontend with GitLab Pages

## JWT Authorization Flow
1. User enters secret key
2. Frontend POSTs to /auth
3. Flask validates key
4. Flask returns JWT token
5. Frontend sends Authorization: Bearer <token> for /movies

## Hardest Part
Integrating WSL, Node/npm, React, Flask, JWT, CORS, Sprites.dev, and GitLab Pages into one deployed system. I had to use multiple terminals to accomplish the testing locally. Also, needed to put in venv mode. So, the venv-related stuff didn't confuse Gitlab, I added those components into my .gitignore file.


## Redeploy Flask to Sprites.dev

1. Install CLI
curl -fsSL https://sprites.dev/install.sh | sh

2. Create or use existing Sprite
sprite create michael-week5-server
sprite use michael-week5-server

3. Upload updated backend files
sprite exec --file server/requirements.txt:/home/sprite/requirements.txt echo uploaded
sprite exec --file server/app.py:/home/sprite/app.py echo uploaded

4. Install dependencies
sprite exec -- pip install -r /home/sprite/requirements.txt

5. Start or restart Flask service
sprite exec -- sprite-env services create flask-server --cmd python --args /home/sprite/app.py

6. Make public
sprite url update --auth public

7. View deployment info
sprite info