# Playwright की ऑफिशियल Python इमेज - इसमें Chromium और सभी OS लाइब्रेरीज़ पहले से हैं
FROM mcr.microsoft.com/playwright/python:v1.48.0-jammy

# वर्किंग डायरेक्टरी
WORKDIR /app

# पहले requirements.txt कॉपी करें (Docker cache का फायदा उठाने के लिए)
COPY requirements.txt .

# Python डिपेंडेंसीज़ इंस्टॉल करें
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# बाकी ऐप्लिकेशन कोड कॉपी करें
COPY . .

# Render डिफ़ॉल्ट रूप से PORT env var देता है
ENV PORT=10000
EXPOSE 10000

# ऐप्लिकेशन स्टार्ट करें
CMD uvicorn main:app --host 0.0.0.0 --port ${PORT}
