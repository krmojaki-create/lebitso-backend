# Lebitso Backend API - Python + FastAPI

A secure backend server for the Bitso Lebitso App that handles AI-powered name generation, descriptions, and personalized story generation using OpenAI's GPT-4.

## 🚀 Quick Start

### Prerequisites
- Python 3.10 or higher
- pip (Python package manager)

### Setup

1. **Create Virtual Environment**
   ```bash
   cd lebitso_backend
   python -m venv venv
   ```

2. **Activate Virtual Environment**
   
   **Windows:**
   ```bash
   .\venv\Scripts\Activate.ps1
   ```
   
   **macOS/Linux:**
   ```bash
   source venv/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure Environment Variables**
   
   Edit `.env` file with your actual API keys:
   ```env
   OPENAI_API_KEY=sk-proj-YOUR_ACTUAL_KEY
   GEMINI_API_KEY=YOUR_ACTUAL_GEMINI_KEY
   FIREBASE_PROJECT_ID=your-project-id
  FIREBASE_CREDENTIALS_PATH=./firebase-service-account.json
  PUBLIC_API_URL=https://api.lebitso.app
  CORS_ORIGINS=http://localhost:3000,https://lebitso.app,https://www.lebitso.app
  ALLOW_INSECURE_AUTH=true
  ENV=development
  PAYSTACK_PUBLIC_KEY=pk_test_...
  PAYSTACK_SECRET_KEY=sk_test_...
   ```

  **Security note:**
  - `PAYSTACK_SECRET_KEY` must stay **server-only** in this backend `.env`.
  - Flutter should use **only** `PAYSTACK_PUBLIC_KEY`.
  - Never log or return the secret key from any endpoint.

5. **Run the Server**
   
   **Development (with auto-reload):**
   ```bash
  python -m uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload
   ```
   
   **Production:**
   ```bash
  python -m uvicorn app.main:app --host 0.0.0.0 --port 8080
   ```

The API will be available at `http://localhost:8080`.

Production URL: https://api.lebitso.app

## ✅ Tests

Run the smoke test:
```bash
python -m pytest -q
```

## 📚 API Documentation

### Interactive Docs
- **Swagger UI**: http://localhost:8080/docs (local), https://api.lebitso.app/docs (prod)
- **ReDoc**: http://localhost:8080/redoc (local), https://api.lebitso.app/redoc (prod)

### Endpoints

#### Paystack Payments (Backend Only)
```
POST /webhooks/paystack
GET  /payment/complete?reference=...
```

**Webhook security:**
- Paystack signs each webhook with `x-paystack-signature`.
- The backend verifies the signature using `PAYSTACK_SECRET_KEY` before processing.

**Transaction verification:**
- The backend calls Paystack to verify the transaction reference.
- On success, the user is marked as premium in Firestore (using `metadata.uid` or `metadata.user_id`).

**Callback flow:**
- Flutter redirects to `/payment/complete?reference=...`.
- Backend returns the transaction status and basic details.

#### 1. Health Check
```
GET /health
```
Returns server status and configuration.

**Response:**
```json
{
  "status": "ok",
  "timestamp": "2026-02-04T14:50:00.000Z",
  "service": "Lebitso Backend API",
  "firebase_initialized": false
}
```

## 🐳 Docker (Cloud Run)

Build the image:
```bash
docker build -t lebitso-backend .
```

Run locally (Cloud Run requires port 8080):
```bash
docker run --rm -p 8080:8080 --env-file .env lebitso-backend
```

#### 2. Generate Baby Names
```
POST /ai/name-generate
Authorization: Bearer <FIREBASE_ID_TOKEN>
Content-Type: application/json
```

**Request Body:**
```json
{
  "gender": "girl",
  "origins": ["Hebrew", "Greek"],
  "styles": ["classic", "modern"],
  "meanings": ["strong", "brave"],
  "minLength": 4,
  "maxLength": 8,
  "numberOfSuggestions": 10,
  "customRequirements": "Should sound melodic"
}
```

**Response:**
```json
{
  "names": [
    {
      "id": "uuid-string",
      "name": "Sophia",
      "meaning": "wisdom",
      "detailedMeaning": "A classic name meaning wisdom in Greek origin...",
      "origin": "Greek",
      "gender": "girl",
      "culturalSignificance": ["Popular in European cultures", "Often associated with philosophers"],
      "pronunciation": "so-FEE-uh",
      "popularity": 85,
      "variations": ["Sofia", "Sophie"],
      "generatedAt": "2026-02-04T14:50:00.000Z"
    }
  ],
  "count": 10
}
```

#### 3. Describe a Baby Name
```
POST /ai/name-describe
Authorization: Bearer <FIREBASE_ID_TOKEN>
Content-Type: application/json
```

**Request Body:**
```json
{
  "name": "Sophia",
  "gender": "girl",
  "origins": ["Greek"],
  "styles": ["classic"],
  "customRequirements": null
}
```

**Response:**
```json
{
  "id": "uuid-string",
  "name": "Sophia",
  "meaning": "wisdom",
  "detailedMeaning": "Derived from the Greek word 'sophia'...",
  "origin": "Greek",
  "gender": "girl",
  "culturalSignificance": ["Associated with wisdom and knowledge"],
  "pronunciation": "so-FEE-uh",
  "popularity": 85,
  "variations": ["Sofia", "Sophie"],
  "generatedAt": "2026-02-04T14:50:00.000Z"
}
```

#### 4. Generate Personalized Story
```
POST /ai/story-generate
Authorization: Bearer <FIREBASE_ID_TOKEN>
Content-Type: application/json
```

**Request Body:**
```json
{
  "babyName": "Sophia",
  "pronouns": "she/her",
  "nameMeaningOrigin": "From Greek meaning 'wisdom'",
  "reasonForName": "Parents loved the meaning",
  "parentsNames": "Maria and Giovanni",
  "parentMessage": "We hope you grow up to be wise and kind",
  "storySetting": "A magical forest kingdom",
  "tone": "whimsical and heartwarming",
  "culturalElements": "Italian heritage",
  "useExtendedFormat": true
}
```

**Response:**
```json
{
  "title": "Sophia's Journey of Wisdom",
  "parentsPreface": "Dear Sophia, here is your special story...",
  "mainStory": "Once upon a time in a magical forest...",
  "closingPromise": "With all our love, Maria and Giovanni",
  "createdAt": "2026-02-04T14:50:00.000Z",
  "babyName": "Sophia",
  "parentsNames": "Maria and Giovanni",
  "pronouns": "she/her",
  "isExtendedStory": true,
  "pages": [
    {
      "pageNumber": 1,
      "text": "Once upon a time in a magical forest kingdom...",
      "illustrationPrompt": "A beautiful forest scene with magical creatures..."
    }
  ]
}
```

## 🔐 Authentication

### Development Mode (No Firebase Credentials)
When Firebase credentials are not available, the API runs in **development mode** without authentication. All endpoints are accessible without a token.

### Production Mode (With Firebase)
1. Add your Firebase credentials file to `.env`:
   ```env
   FIREBASE_CREDENTIALS_PATH=./firebase-key.json
   ```

2. Include Firebase ID token in authorization header:
   ```
   Authorization: Bearer <FIREBASE_ID_TOKEN>
   ```

## 📋 Project Structure

```
lebitso_backend/
├── main.py                 # Main FastAPI application
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (not in git)
├── firebase-key.json       # Firebase credentials (not in git)
├── test_api.ps1           # PowerShell test script
└── venv/                  # Virtual environment
```

## 🔧 Customization

### Adjust Model
Change the OpenAI model in `main.py`:
```python
model="gpt-4"  # or "gpt-3.5-turbo" for faster/cheaper responses
```

### Adjust Temperature
Modify creativity level (0-1):
- Lower (0.7) = More consistent results
- Higher (0.9) = More creative results

### Add Rate Limiting
Install and configure:
```bash
pip install slowapi
```

## 📦 Dependencies

- **fastapi** - Web framework
- **uvicorn** - ASGI server
- **openai** - OpenAI API client
- **firebase-admin** - Firebase authentication
- **pydantic** - Data validation
- **python-dotenv** - Environment variable management

See `requirements.txt` for exact versions.

## 🚢 Deployment

### Google Cloud Run
```bash
# Build container
gcloud builds submit --tag gcr.io/PROJECT_ID/lebitso-backend

# Deploy
gcloud run deploy lebitso-backend \
  --image gcr.io/PROJECT_ID/lebitso-backend \
  --platform managed \
  --region us-central1 \
  --set-env-vars "OPENAI_API_KEY=YOUR_KEY,FIREBASE_PROJECT_ID=YOUR_PROJECT"
```

### Heroku
```bash
heroku create your-lebitso-backend
git push heroku main
```

### Docker
```bash
docker build -t lebitso-backend .
docker run -p 8080:8080 -e OPENAI_API_KEY=YOUR_KEY lebitso-backend
```

Create a `Dockerfile`:
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
```

## 🧪 Testing

### Using cURL
```bash
# Health check
curl http://localhost:8080/health

# Production health check
curl https://api.lebitso.app/health

# Generate names (development mode)
curl -X POST http://localhost:8080/ai/name-generate \
  -H "Content-Type: application/json" \
  -d '{"gender":"girl","origins":["Hebrew"],"numberOfSuggestions":3}'

# Production example
curl -X POST https://api.lebitso.app/ai/name-generate \
  -H "Content-Type: application/json" \
  -d '{"gender":"girl","origins":["Hebrew"],"numberOfSuggestions":3}'
```

### Using PowerShell Test Script
```bash
powershell .\test_api.ps1
```

## 🐛 Troubleshooting

### Firebase Credentials Error
The app runs in development mode without credentials. To use Firebase:
1. Download Firebase service account key from Firebase Console
2. Save as `firebase-key.json`
3. Update `.env` with path

### OpenAI API Key Error
Ensure `OPENAI_API_KEY` is set in `.env`:
```
OPENAI_API_KEY=sk-proj-... (full key with prefix)
```

### Port Already in Use
Change port in startup command:
```bash
python -m uvicorn main:app --host 0.0.0.0 --port 8081
```

### Module Not Found
Ensure virtual environment is activated:
```bash
# Windows
.\venv\Scripts\Activate.ps1

# macOS/Linux
source venv/bin/activate
```

## 📖 Documentation Files

- [BACKEND_SETUP_GUIDE.md](../BACKEND_SETUP_GUIDE.md) - Full setup instructions
- [main.py](./main.py) - Application source code

## 🔗 Integration with Flutter App

Update Flutter app to use this backend:

```bash
flutter run -d chrome \
  --dart-define=API_BASE_URL=http://localhost:8080 \
  --dart-define=USE_CLIENT_AI=false
```

For production:
```bash
flutter run -d chrome \
  --dart-define=API_BASE_URL=https://api.lebitso.app \
  --dart-define=USE_CLIENT_AI=false
```

## 📝 License

Same as main Bitso project

## 🆘 Support

For issues or questions:
1. Check the [troubleshooting section](#-troubleshooting)
2. Review [BACKEND_SETUP_GUIDE.md](../BACKEND_SETUP_GUIDE.md)
3. Check [main.py](./main.py) documentation

---

**Created**: February 4, 2026
**Last Updated**: February 4, 2026
**Status**: ✅ Ready for Development and Testing
