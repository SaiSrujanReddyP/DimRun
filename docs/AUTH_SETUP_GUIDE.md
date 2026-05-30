# Authentication Setup Guide

This guide walks you through setting up Clerk authentication for the Deep Image Matching Pipeline Runner.

## 🎯 Overview

The application now includes:
- ✅ **Landing Page** - Public homepage with features and CTA
- ✅ **Sign In/Sign Up** - Clerk-powered authentication
- ✅ **Protected Dashboard** - Requires authentication
- ✅ **JWT Verification** - Backend validates user tokens
- ✅ **User Button** - Profile management and sign out

## 📋 Prerequisites

- Node.js 18+ and npm
- Python 3.9+
- Clerk account (free tier available)

## 🚀 Quick Start (15 minutes)

### Step 1: Get Clerk API Keys (5 minutes)

1. Go to [https://clerk.com](https://clerk.com)
2. Sign up or log in
3. Click "Add Application"
4. Choose your application name
5. Select authentication methods (Email, Google, GitHub, etc.)
6. Copy your API keys from the dashboard:
   - `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY` (starts with `pk_test_` or `pk_live_`)
   - `CLERK_SECRET_KEY` (starts with `sk_test_` or `sk_live_`)

### Step 2: Configure Frontend (3 minutes)

1. Navigate to frontend directory:
   ```bash
   cd frontend
   ```

2. Copy the example environment file:
   ```bash
   cp .env.local.example .env.local
   ```

3. Edit `frontend/.env.local` and add your Clerk keys:
   ```bash
   # API URLs
   NEXT_PUBLIC_API_URL=http://localhost:8000
   NEXT_PUBLIC_WS_URL=ws://localhost:8000

   # Clerk Authentication
   NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=pk_test_your_key_here
   CLERK_SECRET_KEY=sk_test_your_key_here

   # Clerk URLs (these defaults work for most cases)
   NEXT_PUBLIC_CLERK_SIGN_IN_URL=/sign-in
   NEXT_PUBLIC_CLERK_SIGN_UP_URL=/sign-up
   NEXT_PUBLIC_CLERK_AFTER_SIGN_IN_URL=/dashboard
   NEXT_PUBLIC_CLERK_AFTER_SIGN_UP_URL=/dashboard
   ```

4. Install dependencies:
   ```bash
   npm install
   ```

### Step 3: Configure Backend (3 minutes)

1. Navigate to backend directory:
   ```bash
   cd backend
   ```

2. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

3. Edit `backend/.env` and add your Clerk keys:
   ```bash
   # ... other configuration ...

   # Clerk Authentication
   CLERK_SECRET_KEY=sk_test_your_key_here
   NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=pk_test_your_key_here
   ```

4. Install new dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Step 4: Start the Application (2 minutes)

1. Start the backend (in `backend/` directory):
   ```bash
   uvicorn app.main:app --reload
   ```

2. Start the frontend (in `frontend/` directory, new terminal):
   ```bash
   npm run dev
   ```

3. Open your browser to [http://localhost:3000](http://localhost:3000)

### Step 5: Test Authentication (2 minutes)

1. You should see the landing page
2. Click "Get Started" or "Sign Up"
3. Create an account using email or OAuth
4. You'll be redirected to the dashboard
5. Try uploading a file and running a pipeline
6. Click your profile picture to sign out

## 🎨 What's New

### Frontend Changes

#### New Pages
- **`/`** - Landing page (public)
- **`/sign-in`** - Sign in page (public)
- **`/sign-up`** - Sign up page (public)
- **`/dashboard`** - Protected dashboard (requires auth)

#### Updated Components
- **Layout** - Now includes `ClerkProvider`
- **Middleware** - Protects routes automatically
- **Dashboard** - Added `UserButton` for profile management

### Backend Changes

#### New Modules
- **`app/auth/clerk.py`** - JWT verification utilities
- **`app/auth/__init__.py`** - Auth module initialization

#### New Dependencies
- `pyjwt[crypto]==2.8.0` - JWT token handling
- `cryptography==42.0.0` - Cryptographic operations
- `requests==2.31.0` - HTTP requests for JWKS

#### Updated Configuration
- Added Clerk settings to `app/config.py`
- Updated `.env.example` with auth variables

## 🔒 Protecting Backend Routes (Optional)

To require authentication for backend endpoints, add the `require_auth` dependency:

```python
from fastapi import Depends
from app.auth.clerk import require_auth

@router.post("/upload")
async def upload_file(
    file: UploadFile,
    user = Depends(require_auth)  # Add this line
):
    user_id = user["sub"]  # Get user ID from token
    # ... rest of your code
```

### Available Auth Dependencies

1. **`require_auth`** - Requires authentication (raises 401 if not authenticated)
   ```python
   async def protected_route(user = Depends(require_auth)):
       user_id = user["sub"]
   ```

2. **`get_current_user`** - Same as `require_auth` (alias for clarity)
   ```python
   async def protected_route(user = Depends(get_current_user)):
       user_id = user["sub"]
   ```

3. **`get_optional_user`** - Optional authentication (returns None if not authenticated)
   ```python
   async def optional_route(user = Depends(get_optional_user)):
       if user:
           return f"Hello {user['sub']}"
       return "Hello guest"
   ```

## 🧪 Testing

### Test Without Authentication
1. Visit [http://localhost:3000](http://localhost:3000)
2. You should see the landing page
3. Try accessing [http://localhost:3000/dashboard](http://localhost:3000/dashboard)
4. You should be redirected to sign-in

### Test With Authentication
1. Sign up for an account
2. You should be redirected to `/dashboard`
3. Upload a file and run a pipeline
4. Check that everything works as before

### Test Backend JWT (if routes are protected)
1. Get your JWT token from browser DevTools:
   ```javascript
   // In browser console
   await window.Clerk.session.getToken()
   ```

2. Test API with curl:
   ```bash
   curl -H "Authorization: Bearer YOUR_TOKEN_HERE" \
        http://localhost:8000/api/upload
   ```

## 🎨 Customizing Clerk UI

You can customize the appearance of Clerk components in your pages:

```typescript
<SignIn 
  appearance={{
    elements: {
      rootBox: "mx-auto",
      card: "shadow-xl border-2 border-blue-500"
    },
    variables: {
      colorPrimary: "#3b82f6"
    }
  }}
/>
```

See [Clerk's theming docs](https://clerk.com/docs/components/customization/overview) for more options.

## 🌐 Clerk Dashboard Configuration

### Recommended Settings

1. **Authentication Methods**
   - Email + Password (always enabled)
   - Google OAuth (recommended)
   - GitHub OAuth (optional)

2. **User Profile**
   - Enable profile pictures
   - Allow username changes
   - Collect first/last name

3. **Session Settings**
   - Session lifetime: 7 days
   - Inactivity timeout: 30 minutes

4. **Redirect URLs** (for production)
   - Add your production domain
   - Set allowed redirect URLs

## 🚀 Production Deployment

### Environment Variables for Production

**Frontend (.env.local):**
```bash
NEXT_PUBLIC_API_URL=https://api.yourdomain.com
NEXT_PUBLIC_WS_URL=wss://api.yourdomain.com
NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=pk_live_your_production_key
CLERK_SECRET_KEY=sk_live_your_production_key
```

**Backend (.env):**
```bash
CLERK_SECRET_KEY=sk_live_your_production_key
NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=pk_live_your_production_key
CORS_ORIGINS=["https://yourdomain.com"]
```

### Clerk Production Checklist

1. Switch to production keys in Clerk dashboard
2. Add production domain to allowed origins
3. Configure production redirect URLs
4. Enable rate limiting
5. Set up webhook endpoints (optional)

## 🔧 Troubleshooting

### "Invalid token" errors
- Check that both frontend and backend have the same Clerk keys
- Verify the token hasn't expired
- Ensure CORS is configured correctly

### Redirect loops
- Check that middleware public routes include `/`, `/sign-in`, `/sign-up`
- Verify redirect URLs in `.env.local`

### "Failed to fetch JWKS" errors
- Check internet connectivity
- Verify `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY` is correct
- Check Clerk service status

### Backend not requiring auth
- Make sure you added `Depends(require_auth)` to your routes
- Check that JWT dependencies are installed
- Verify backend has Clerk keys in `.env`

## 📚 Additional Resources

- [Clerk Documentation](https://clerk.com/docs)
- [Next.js Middleware Guide](https://clerk.com/docs/references/nextjs/auth-middleware)
- [JWT Verification](https://clerk.com/docs/backend-requests/handling/manual-jwt)
- [Clerk Components](https://clerk.com/docs/components/overview)

## 🎯 Next Steps

Now that authentication is set up, you can:

1. **Add User-Specific Storage** - Store uploads per user
2. **Implement Usage Tracking** - Track pipeline runs per user
3. **Add Billing** - Integrate Stripe for paid plans
4. **Add S3 Storage** - Store results in AWS S3
5. **Deploy to AWS ECS** - Scale your application

See `FULL_STACK_IMPLEMENTATION_PLAN.md` for the complete roadmap.

---

**Status**: ✅ Authentication fully implemented and ready to use!

**Estimated Setup Time**: 15 minutes

**Support**: Check the troubleshooting section or open an issue on GitHub.
