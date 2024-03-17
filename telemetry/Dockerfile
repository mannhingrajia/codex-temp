FROM python:3.9.13

WORKDIR /app

# copy requirements first, so the pip install is cached if no requirements are changed
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV PYTHONUNBUFFERED=1

CMD [ "python", "server.py" ]