# 1. Use an official base image
FROM python:3.12-slim

# 2. Set the working directory inside the container
WORKDIR /app

# 3. Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# 4. Copy dependency files first (to leverage Docker build caching)
COPY requirements.txt .

# 5. Install system dependencies and Python packages
RUN pip install --no-cache-dir -r requirements.txt

# 6. Copy the rest of the application source code
COPY . .

# 7. Document the port the container listens on
EXPOSE 5000

# 8. Define the default command to run the app
CMD ["python", "app.py"]
