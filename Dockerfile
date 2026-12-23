FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY pyproject.toml ./
COPY core/ ./core/
COPY agents/ ./agents/
COPY skills/ ./skills/
COPY providers/ ./providers/
COPY creative/ ./creative/
COPY story/ ./story/
COPY universe/ ./universe/
COPY directing/ ./directing/
COPY storyboard/ ./storyboard/
COPY production/ ./production/
COPY casting/ ./casting/
COPY design/ ./design/
COPY media/ ./media/
COPY vfx/ ./vfx/
COPY animation/ ./animation/
COPY editing/ ./editing/
COPY audio/ ./audio/
COPY colour/ ./colour/
COPY legal/ ./legal/
COPY finance/ ./finance/
COPY marketing/ ./marketing/
COPY distribution/ ./distribution/
COPY quality/ ./quality/
COPY release/ ./release/
COPY interfaces/ ./interfaces/

RUN pip install --no-cache-dir -e .

EXPOSE 8000
CMD ["uvicorn", "interfaces.api.app:app", "--host", "0.0.0.0", "--port", "8000"]
