FROM python:3.11-slim
WORKDIR /app
COPY app.py p2.py /app/
RUN python /app/p2.py
USER 10014
EXPOSE 8000
CMD ["python", "/app/app.py", "run"]
