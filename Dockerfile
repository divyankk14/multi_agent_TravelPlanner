FROM  python:3.11-slim

WORKDIR /app

COPY . . 

RUN pip install -r requirements.txt

EXPOSE 8501

CMD ["streamlit", "run", "frontend.py", "--server.address=0.0.0.0", "--server.port=8501"]