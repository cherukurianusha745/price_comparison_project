# from rest_framework.views import APIView
# from rest_framework.response import Response
# from rest_framework import status
# from django.contrib.auth import authenticate, login, logout
# from django.contrib.auth.models import User
# from .serializers import RegisterSerializer, GoogleAuthSerializer
# from .models import UserProfile

# # ✅ REGISTER VIEW - FIXED
# class RegisterView(APIView):
#     def post(self, request):
#         serializer = RegisterSerializer(data=request.data)
#         if serializer.is_valid():
#             try:
#                 user = serializer.save()
#                 return Response(
#                     {
#                         "message": "Registration successful", 
#                         "success": True,
#                         "username": user.username,
#                         "email": user.email,
#                         "role": user.profile.role
#                     },
#                     status=status.HTTP_201_CREATED
#                 )
#             except Exception as e:
#                 return Response(
#                     {"error": str(e), "success": False},
#                     status=status.HTTP_400_BAD_REQUEST
#                 )
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# # ✅ LOGIN VIEW - FIXED
# class LoginView(APIView):
#     def post(self, request):
#         username = request.data.get("username")
#         password = request.data.get("password")

#         if not username or not password:
#             return Response(
#                 {"error": "Username and password required", "success": False},
#                 status=status.HTTP_400_BAD_REQUEST
#             )

#         user = authenticate(request, username=username, password=password)

#         if user is None:
#             return Response(
#                 {"error": "Invalid username or password", "success": False},
#                 status=status.HTTP_401_UNAUTHORIZED
#             )

#         # Log the user in (creates session)
#         login(request, user)

#         # Check if profile exists
#         try:
#             profile = user.profile
#         except UserProfile.DoesNotExist:
#             profile = UserProfile.objects.create(user=user, role='viewer')

#         return Response(
#             {
#                 "message": "Login successful",
#                 "success": True,
#                 "username": user.username,
#                 "email": user.email,
#                 "is_admin": profile.role == 'admin',
#                 "role": profile.role,
#                 "user_id": user.id
#             },
#             status=status.HTTP_200_OK
#         )

# # ✅ GOOGLE LOGIN VIEW - FIXED
# class GoogleLoginView(APIView):
#     def post(self, request):
#         serializer = GoogleAuthSerializer(data=request.data)
        
#         if not serializer.is_valid():
#             return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
#         email = serializer.validated_data['email']
#         google_id = serializer.validated_data['sub']
        
#         try:
#             user = User.objects.get(email=email)
#             # Profile should exist from signal, but check just in case
#             try:
#                 profile = user.profile
#             except UserProfile.DoesNotExist:
#                 profile = UserProfile.objects.create(user=user, role='viewer')
                
#         except User.DoesNotExist:
#             # Create new user
#             username = email.split('@')[0]
#             base_username = username
#             counter = 1
            
#             while User.objects.filter(username=username).exists():
#                 username = f"{base_username}{counter}"
#                 counter += 1
            
#             user = User.objects.create_user(
#                 username=username,
#                 email=email,
#                 password=None
#             )
            
#             # Profile will be auto-created by signal, then update role
#             user.profile.role = 'viewer'
#             user.profile.save()
        
#         # Log the user in
#         login(request, user)
        
#         return Response(
#             {
#                 "message": "Google login successful",
#                 "success": True,
#                 "username": user.username,
#                 "email": user.email,
#                 "is_admin": user.profile.role == 'admin',
#                 "role": user.profile.role,
#                 "user_id": user.id
#             },
#             status=status.HTTP_200_OK
#         )
# users/views.py
# users/views.py
# users/views.py
# users/views.py
# users/views.py
# users/views.py (allauth version)
# users/views.py
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth import get_user_model
from django.conf import settings
import json
import re
import secrets
from google.oauth2 import id_token
from google.auth.transport import requests

User = get_user_model()


# ---------------- GOOGLE LOGIN ----------------

@csrf_exempt
@require_http_methods(["POST"])
def google_login(request):
    """Handle Google OAuth login"""
    
    try:
        data = json.loads(request.body)
        
        # Check if token is provided (either as 'token' or 'access_token')
        token = data.get("token") or data.get("access_token")
        
        if not token:
            return JsonResponse({"error": "Token required"}, status=400)
        
        print(f"Received token: {token[:50]}...")  # Log first 50 chars for debugging
        
        try:
            # Verify Google token
            idinfo = id_token.verify_oauth2_token(
                token,
                requests.Request(),
                settings.GOOGLE_CLIENT_ID
            )
            
            print(f"Verified user: {idinfo.get('email')}")
            
        except ValueError as e:
            print(f"Token verification failed: {str(e)}")
            # If token verification fails, try to get user info from Google API
            # This is a fallback for access tokens
            import requests as http_requests
            
            # Try to get user info using the token
            headers = {'Authorization': f'Bearer {token}'}
            response = http_requests.get('https://www.googleapis.com/oauth2/v3/userinfo', headers=headers)
            
            if response.status_code == 200:
                idinfo = response.json()
                print(f"Got user info from API: {idinfo.get('email')}")
            else:
                return JsonResponse({"error": "Invalid Google token"}, status=400)
        
        email = idinfo.get("email")
        name = idinfo.get("name")
        given_name = idinfo.get("given_name", "")
        family_name = idinfo.get("family_name", "")
        picture = idinfo.get("picture", "")
        
        if not email:
            return JsonResponse({'error': 'Email not provided by Google'}, status=400)
        
        # Get or create user
        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                "username": email.split("@")[0],
                "first_name": given_name or name or "",
                "last_name": family_name or ""
            }
        )
        
        # If user was created, set a random password
        if created:
            user.set_password(secrets.token_urlsafe(32))
            user.save()
            
            # Create user profile
            from users.models import UserProfile
            UserProfile.objects.get_or_create(
                user=user,
                defaults={"role": "viewer"}
            )
        
        # Log the user in
        auth_login(request, user)
        
        # Get user role
        role = "viewer"
        try:
            if hasattr(user, "profile"):
                role = user.profile.role
        except:
            pass
        
        return JsonResponse({
            "message": "Google login successful",
            "user": {
                "username": user.username,
                "email": user.email,
                "user_id": user.id,
                "is_admin": user.is_superuser,
                "role": "admin" if user.is_superuser else role,
            }
        })
        
    except Exception as e:
        print("Google login error:", str(e))
        import traceback
        traceback.print_exc()
        return JsonResponse({"error": str(e)}, status=500)


# ---------------- REGISTER ----------------

@csrf_exempt
@require_http_methods(["POST"])
def register(request):
    try:
        data = json.loads(request.body)

        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        password2 = data.get('password2')
        role = data.get('role', 'viewer')

        errors = {}

        if not username:
            errors['username'] = 'Username required'
        elif User.objects.filter(username=username).exists():
            errors['username'] = 'Username already exists'

        if not email:
            errors['email'] = 'Email required'
        elif not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            errors['email'] = 'Invalid email'
        elif User.objects.filter(email=email).exists():
            errors['email'] = 'Email already exists'

        if not password:
            errors['password'] = 'Password required'

        if password != password2:
            errors['password2'] = 'Passwords do not match'

        if errors:
            return JsonResponse({"errors": errors}, status=400)

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        from users.models import UserProfile

        profile, created = UserProfile.objects.get_or_create(
            user=user,
            defaults={"role": role}
        )

        return JsonResponse({
            "message": "Registration successful",
            "user": {
                "username": user.username,
                "email": user.email,
                "user_id": user.id,
                "role": profile.role
            }
        }, status=201)

    except Exception as e:
        print("Registration error:", str(e))
        return JsonResponse({"error": str(e)}, status=500)


# ---------------- LOGIN ----------------

@csrf_exempt
@require_http_methods(["POST"])
def login(request):
    try:
        data = json.loads(request.body)

        username = data.get("username")
        password = data.get("password")

        if not username or not password:
            return JsonResponse({
                "error": "Username and password required"
            }, status=400)

        user = authenticate(request, username=username, password=password)

        if user is None:
            return JsonResponse({
                "error": "Invalid credentials"
            }, status=400)

        auth_login(request, user)

        role = "viewer"

        try:
            if hasattr(user, "profile"):
                role = user.profile.role
        except:
            pass

        return JsonResponse({
            "message": "Login successful",
            "user": {
                "username": user.username,
                "email": user.email,
                "user_id": user.id,
                "is_admin": user.is_superuser,
                "role": "admin" if user.is_superuser else role
            }
        })

    except Exception as e:
        print("Login error:", str(e))
        return JsonResponse({"error": str(e)}, status=500)


# ---------------- CHECK USER ----------------

@csrf_exempt
@require_http_methods(["POST"])
def check_user_exists(request):
    try:
        data = json.loads(request.body)

        email = data.get("email")
        username = data.get("username")

        response = {
            "email_exists": False,
            "username_exists": False
        }

        if email:
            response["email_exists"] = User.objects.filter(email=email).exists()

        if username:
            response["username_exists"] = User.objects.filter(username=username).exists()

        return JsonResponse(response)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)


# ---------------- TEST API ----------------

@csrf_exempt
def test(request):
    return JsonResponse({
        "message": "API is working",
        "method": request.method
    })