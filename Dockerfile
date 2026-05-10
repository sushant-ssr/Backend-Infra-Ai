FROM python:3.11.15


WORKDIR /usr/src/app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD [ "uvicorn", "app.main2:app", "--host", "0.0.0.0", "--port", "8000" ]