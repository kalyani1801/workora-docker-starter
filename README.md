# Flask starter app in Docker

**Workora Cloud Computing — Task 4: Containerise an App with Docker**

- Name: Cloud Computing Learner
- Date: 29 December 2026
- Where I ran Docker: Google Cloud Shell (confirm this when you run it)
- Docker version: Run `docker --version` and replace this line with the output.

## What this is

This is a small Flask website that displays a greeting and the server time. This repository adds a Dockerfile and a `.dockerignore` file so the app can be built and run consistently in a container.

## Build and run it

```bash
docker build -t starter-app .
docker run -d --name starter-app -p 8080:8000 starter-app
```

Open `http://localhost:8080` in the same environment, or use the forwarded port / web preview if running in a cloud workspace.

To inspect and stop it:

```bash
docker ps
docker logs starter-app
docker stop starter-app
docker rm starter-app
```

## My Dockerfile

```dockerfile
FROM python:3.13-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
RUN useradd --create-home appuser
USER appuser
EXPOSE 8000
CMD ["python", "app.py"]
```

## Every line explained

| Dockerfile line | What it does | Why it is there |
|---|---|---|
| `FROM python:3.13-slim` | Starts from the official slim Python 3.13 image. | Provides Python while keeping the base image smaller than the full image. |
| `WORKDIR /app` | Sets `/app` as the working directory. | Keeps application files together and makes later paths predictable. |
| `ENV PYTHONDONTWRITEBYTECODE=1` | Stops Python writing `.pyc` bytecode files. | Avoids unnecessary cache files in the container. |
| `ENV PYTHONUNBUFFERED=1` | Makes Python output unbuffered. | Logs appear promptly in `docker logs`. |
| `COPY requirements.txt .` | Copies the dependency list into `/app`. | Lets Docker install dependencies before copying frequently changed app code. |
| `RUN pip install --no-cache-dir -r requirements.txt` | Installs Flask from the requirements file. | `--no-cache-dir` avoids keeping pip's download cache in the image. |
| `COPY app.py .` | Copies the Flask application into the image. | Makes the app code available when the container starts. |
| `RUN useradd --create-home appuser` | Creates a dedicated Linux user. | Allows the app to run without root privileges. |
| `USER appuser` | Switches to the unprivileged user. | Reduces risk if the application is compromised. |
| `EXPOSE 8000` | Documents the app's listening port. | Helps readers know which container port to publish. |
| `CMD ["python", "app.py"]` | Starts the Flask app when the container runs. | Uses exec form so the process can receive stop signals directly. |

## What .dockerignore leaves out

| Pattern | Why it stays out |
|---|---|
| `.venv` | A local virtual environment is large and specific to one machine. |
| `__pycache__` | Python cache files are not needed in the image. |
| `*.py[cod]` | Excludes compiled Python bytecode. |
| `.git` | Git history is not needed to run the app. |
| `.env` | Local environment files may contain private settings or secrets. |

## Size and build cache

After building, record the actual values from:

```bash
docker image ls starter-app
docker history starter-app
```

The requirements file is copied and installed before `app.py`. Therefore, changing only `app.py` should reuse the dependency-installation layer from cache. Verify by rebuilding with `docker build -t starter-app .` after changing the app code. Record the exact image size and cache output from your own terminal.

## Screenshots

### Docker Build Success
<img width="1412" height="575" alt="Screenshot 2026-12-29 154401" src="https://github.com/user-attachments/assets/384a2ca1-74e8-4ee2-945c-c158d65afb59" />

### verification
<img width="1907" height="502" alt="image" src="https://github.com/user-attachments/assets/79ba6ebd-47d9-4197-a1e0-7521b80d3db4" />

## The checker

Run `python3 check_dockerfile.py` in this folder and paste the real output here.

## What this task taught me

- A container packages the app and its dependencies together, so it can run consistently without manually installing Flask on every machine.
- A common mistake is using the wrong build folder or port mapping. I checked that the container port 8000 maps to host port 8080.
- Before real users access the app, I would use a production WSGI server, pin dependency versions, add health checks and review security settings.
