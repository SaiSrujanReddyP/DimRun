# Authentication Flow Diagram

## 🔐 Complete Authentication Architecture

### User Journey Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER JOURNEY                             │
└─────────────────────────────────────────────────────────────────┘

1. FIRST VISIT (Not Authenticated)
   ┌──────────┐
   │  Browser │
   └────┬─────┘
        │ GET /
        ▼
   ┌──────────────┐
   │ Landing Page │  ◄── Public route
   │      /       │      Shows features, CTA buttons
   └──────┬───────┘
          │ Click "Get Started"
          ▼
   ┌──────────────┐
   │  /sign-up    │  ◄── Clerk SignUp component
   └──────┬───────┘
          │ Create account
          ▼
   ┌──────────────┐
   │  /dashboard  │  ◄── Protected route
   │              │      Redirected after signup
   └──────────────┘


2. RETURNING USER (Has Account)
   ┌──────────┐
   │  Browser │
   └────┬─────┘
        │ GET /
        ▼
   ┌──────────────┐
   │ Landing Page │
   └──────┬───────┘
          │ Click "Sign In"
          ▼
   ┌──────────────┐
   │  /sign-in    │  ◄── Clerk SignIn component
   └──────┬───────┘
          │ Enter credentials
          ▼
   ┌──────────────┐
   │  /dashboard  │  ◄── Protected route
   │              │      Redirected after signin
   └──────────────┘


3. AUTHENTICATED USER (Already Signed In)
   ┌──────────┐
   │  Browser │
   └────┬─────┘
        │ GET /
        ▼
   ┌──────────────┐
   │  Middleware  │  ◄── Checks auth status
   └──────┬───────┘
          │ User is authenticated
          ▼
   ┌──────────────┐
   │  /dashboard  │  ◄── Auto-redirect
   │              │      Skip landing page
   └──────────────┘
```

### Route Protection Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                    ROUTE PROTECTION                              │
└─────────────────────────────────────────────────────────────────┘

User requests protected route:

   ┌──────────┐
   │  Browser │
   └────┬─────┘
        │ GET /dashboard
        ▼
   ┌──────────────────┐
   │   Middleware     │  ◄── middleware.ts
   │  (Clerk Auth)    │      Intercepts all requests
   └────────┬─────────┘
            │
            ├─── Is user authenticated?
            │
            ├─── YES ──────────────┐
            │                      │
            │                      ▼
            │              ┌──────────────┐
            │              │  Dashboard   │
            │              │   Rendered   │
            │              └──────────────┘
            │
            └─── NO ───────────────┐
                                   │
                                   ▼
                           ┌──────────────┐
                           │  Redirect    │
                           │  /sign-in    │
                           └──────────────┘
```

### API Request Flow (With JWT)

```
┌─────────────────────────────────────────────────────────────────┐
│                    API REQUEST FLOW                              │
└─────────────────────────────────────────────────────────────────┘

User uploads file from dashboard:

   ┌──────────────┐
   │  Dashboard   │
   │  (Frontend)  │
   └──────┬───────┘
          │ POST /api/upload
          │ Authorization: Bearer <JWT_TOKEN>
          ▼
   ┌──────────────────┐
   │  Backend API     │
   │  (FastAPI)       │
   └────────┬─────────┘
            │
            ├─── Route has Depends(require_auth)?
            │
            ├─── YES ──────────────┐
            │                      │
            │                      ▼
            │              ┌──────────────────┐
            │              │  JWT Verifier    │
            │              │  (clerk.py)      │
            │              └────────┬─────────┘
            │                       │
            │                       ├─── Extract token
            │                       ├─── Fetch JWKS
            │                       ├─── Verify signature
            │                       ├─── Check expiration
            │                       │
            │                       ├─── Valid? ──┐
            │                       │             │
            │                       │             ▼
            │                       │     ┌──────────────┐
            │                       │     │  Extract     │
            │                       │     │  user["sub"] │
            │                       │     └──────┬───────┘
            │                       │            │
            │                       │            ▼
            │                       │     ┌──────────────┐
            │                       │     │  Process     │
            │                       │     │  Request     │
            │                       │     └──────────────┘
            │                       │
            │                       └─── Invalid? ──┐
            │                                       │
            │                                       ▼
            │                               ┌──────────────┐
            │                               │  Return 401  │
            │                               │  Unauthorized│
            │                               └──────────────┘
            │
            └─── NO (Optional auth) ───────┐
                                           │
                                           ▼
                                   ┌──────────────┐
                                   │  Process     │
                                   │  Request     │
                                   └──────────────┘
```

### JWT Token Structure

```
┌─────────────────────────────────────────────────────────────────┐
│                      JWT TOKEN                                   │
└─────────────────────────────────────────────────────────────────┘

Header:
{
  "alg": "RS256",
  "typ": "JWT",
  "kid": "ins_..."  ◄── Key ID for JWKS lookup
}

Payload:
{
  "sub": "user_2abc123...",  ◄── User ID
  "email": "user@example.com",
  "iat": 1234567890,         ◄── Issued at
  "exp": 1234571490,         ◄── Expires at
  "iss": "https://clerk.com",
  "aud": "your-app-id"
}

Signature:
RS256(
  base64UrlEncode(header) + "." +
  base64UrlEncode(payload),
  clerk_private_key
)
```

### Clerk Integration Points

```
┌─────────────────────────────────────────────────────────────────┐
│                  CLERK INTEGRATION                               │
└─────────────────────────────────────────────────────────────────┘

Frontend:
┌──────────────────────────────────────┐
│  ClerkProvider (layout.tsx)          │
│  ├── Wraps entire app                │
│  ├── Manages auth state              │
│  └── Provides auth context           │
└──────────────────────────────────────┘
         │
         ├── SignIn Component (/sign-in)
         ├── SignUp Component (/sign-up)
         ├── UserButton Component (dashboard)
         └── useAuth() hook (landing page)

Middleware:
┌──────────────────────────────────────┐
│  authMiddleware (middleware.ts)      │
│  ├── Protects routes                 │
│  ├── Checks authentication           │
│  └── Redirects if needed             │
└──────────────────────────────────────┘

Backend:
┌──────────────────────────────────────┐
│  ClerkAuth (app/auth/clerk.py)       │
│  ├── Fetches JWKS                    │
│  ├── Verifies JWT signature          │
│  ├── Validates expiration            │
│  └── Extracts user info              │
└──────────────────────────────────────┘
```

### File Upload Flow (Complete)

```
┌─────────────────────────────────────────────────────────────────┐
│              COMPLETE FILE UPLOAD FLOW                           │
└─────────────────────────────────────────────────────────────────┘

1. User selects file in dashboard
   ┌──────────────┐
   │  Dashboard   │
   └──────┬───────┘
          │ File selected
          ▼
   ┌──────────────┐
   │ FileUpload   │
   │ Component    │
   └──────┬───────┘
          │ Click "Upload"
          ▼

2. Frontend sends request with JWT
   ┌──────────────────────────────┐
   │  axios.post('/api/upload')   │
   │  Headers:                    │
   │    Authorization: Bearer JWT │
   │  Body:                       │
   │    FormData with file        │
   └──────────┬───────────────────┘
              │
              ▼

3. Backend receives and validates
   ┌──────────────────────────────┐
   │  FastAPI Route Handler       │
   │  @router.post("/upload")     │
   │  async def upload(           │
   │    file: UploadFile,         │
   │    user = Depends(require_auth) │
   │  )                           │
   └──────────┬───────────────────┘
              │
              ├─── Verify JWT ────────┐
              │                       │
              │                       ▼
              │               ┌──────────────┐
              │               │ clerk.py     │
              │               │ verify_token │
              │               └──────┬───────┘
              │                      │
              │                      ├─── Valid
              │                      │
              ▼                      ▼
   ┌──────────────────────────────┐
   │  Extract user_id = user["sub"]│
   └──────────┬───────────────────┘
              │
              ▼
   ┌──────────────────────────────┐
   │  Save file to:               │
   │  ./uploads/{run_id}/         │
   │  (Future: ./uploads/{user_id}/{run_id}/) │
   └──────────┬───────────────────┘
              │
              ▼
   ┌──────────────────────────────┐
   │  Return success response     │
   │  { run_id: "..." }           │
   └──────────┬───────────────────┘
              │
              ▼
   ┌──────────────────────────────┐
   │  Frontend updates UI         │
   │  Shows success message       │
   └──────────────────────────────┘
```

### Session Management

```
┌─────────────────────────────────────────────────────────────────┐
│                   SESSION MANAGEMENT                             │
└─────────────────────────────────────────────────────────────────┘

Clerk handles all session management:

┌──────────────────────────────────────┐
│  Session Lifecycle                   │
│                                      │
│  1. User signs in                    │
│     └─► Clerk creates session       │
│                                      │
│  2. Session stored in cookie        │
│     └─► Secure, httpOnly            │
│                                      │
│  3. JWT generated on demand         │
│     └─► Short-lived (1 hour)        │
│                                      │
│  4. Auto-refresh before expiry      │
│     └─► Seamless for user           │
│                                      │
│  5. User signs out                  │
│     └─► Session destroyed           │
└──────────────────────────────────────┘

Frontend never stores JWT directly!
Clerk manages everything securely.
```

## 🔑 Key Concepts

### Public vs Protected Routes

**Public Routes** (No auth required):
- `/` - Landing page
- `/sign-in` - Sign in page
- `/sign-up` - Sign up page
- `/api/health` - Health check

**Protected Routes** (Auth required):
- `/dashboard` - Main app interface
- All other routes by default

### JWT Claims

Important claims in the JWT token:
- `sub` - User ID (use this for user identification)
- `email` - User email
- `iat` - Issued at timestamp
- `exp` - Expiration timestamp
- `iss` - Issuer (Clerk)

### Auth Dependencies

Three options for backend routes:

1. **`require_auth`** - Must be authenticated
   ```python
   async def route(user = Depends(require_auth)):
       # user is guaranteed to exist
   ```

2. **`get_current_user`** - Same as require_auth
   ```python
   async def route(user = Depends(get_current_user)):
       # user is guaranteed to exist
   ```

3. **`get_optional_user`** - Optional authentication
   ```python
   async def route(user = Depends(get_optional_user)):
       if user:
           # authenticated
       else:
           # not authenticated
   ```

## 🎯 Security Best Practices

✅ **Implemented:**
- JWT signature verification
- Token expiration checking
- HTTPS in production (recommended)
- Secure session storage
- CORS configuration

⚠️ **Recommended for Production:**
- Rate limiting on auth endpoints
- IP-based blocking for suspicious activity
- Audit logging for auth events
- Multi-factor authentication (Clerk supports this)
- Regular security audits

## 📚 Related Documentation

- **Setup Guide**: `AUTH_SETUP_GUIDE.md`
- **Implementation Details**: `AUTHENTICATION_IMPLEMENTATION_SUMMARY.md`
- **Quick Reference**: `QUICK_REFERENCE.md`
- **Main README**: `README.md`

---

**Visual Guide Version**: 1.0
**Last Updated**: Implementation complete
**Status**: ✅ Production-ready authentication flow
