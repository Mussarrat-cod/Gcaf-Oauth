# Google OAuth2.0 Authentication with FastAPI

This project demonstrates how to implement Google OAuth 2.0 authentication with FastAPI.

## Setup

1. Install Python 3.7+ if you haven't already.

2. Create a virtual environment and activate it:
   ```bash
   python -m venv venv
   # On Windows:
   .\venv\Scripts\activate
   # On macOS/Linux:
   # source venv/bin/activate
   ```

3. Install the required packages:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up Google OAuth 2.0 Credentials:
   - Go to the [Google Cloud Console](https://console.cloud.google.com/)
   - Create a new project or select an existing one
   - Navigate to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "OAuth client ID"
   - Select "Web application" as the application type
   - Add `http://localhost:8000/auth/google/callback` as an authorized redirect URI
   - Copy the Client ID and Client Secret

5. Update the `.env` file with your Google OAuth credentials:
   ```
   GOOGLE_CLIENT_ID=your-google-client-id
   GOOGLE_CLIENT_SECRET=your-google-client-secret
   SECRET_KEY=your-secret-key-here
   ALGORITHM=HS256
   ACCESS_TOKEN_EXPIRE_MINUTES=30
   DATABASE_URL=sqlite:///./test.db
   ```

## Running the Application

1. Start the FastAPI server:
   ```bash
   uvicorn main:app --reload
   ```

2. Open your browser and navigate to:
   ```
   http://localhost:8000/login/google
   ```

## API Endpoints

- `GET /` - Home page
- `GET /login/google` - Initiate Google OAuth login
- `GET /auth/google/callback` - Google OAuth callback URL
- `GET /protected-route` - Example protected route (requires authentication)

## How It Works

1. User clicks the login link which redirects to Google's OAuth 2.0 server
2. After authentication, Google redirects back to the callback URL with an authorization code
3. The server exchanges the authorization code for an access token
4. The access token is used to fetch the user's profile information
5. A JWT token is created and returned to the client for subsequent authenticated requests
