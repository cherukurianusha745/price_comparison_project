// src/pages/Login.jsx
import { useState, useEffect } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useGoogleLogin } from "@react-oauth/google";
import { useAuth } from "../context/AuthContext";
import API from "../services/api";  // Remove testConnection from import
import "./Auth.css";

const Login = () => {
  const [formData, setFormData] = useState({
    username: "",
    password: "",
  });

  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [debugInfo, setDebugInfo] = useState("");

  const [showForgotPassword, setShowForgotPassword] = useState(false);
  const [resetEmail, setResetEmail] = useState("");
  const [resetStep, setResetStep] = useState(1); // 1: email, 2: otp, 3: new password
  const [otp, setOtp] = useState("");

  const [newPassword, setNewPassword] = useState("");
  const [confirmNewPassword, setConfirmNewPassword] = useState("");

  const [showNewPassword, setShowNewPassword] = useState(false);
  const [showConfirmNewPassword, setShowConfirmNewPassword] = useState(false);

  const [resetMessage, setResetMessage] = useState("");
  const [resetError, setResetError] = useState("");
  const [resetLoading, setResetLoading] = useState(false);

  const navigate = useNavigate();
  const { login: authLogin } = useAuth();

  // Test connection on component mount - FIXED VERSION
  useEffect(() => {
    const checkConnection = async () => {
      try {
        // Simple ping to check if backend is running
        const response = await API.get('test/');
        if (response.status === 200) {
          setDebugInfo("✅ Connected to backend");
        } else {
          setDebugInfo("❌ Cannot connect to backend");
        }
      } catch (error) {
        console.error("Connection test failed:", error);
        setDebugInfo("❌ Cannot connect to backend");
      }
    };
    
    checkConnection();
  }, []);

  // =========================
  // TEST FUNCTION - Google Login Backend Test
  // =========================
  const testGoogleLoginBackend = async () => {
    try {
      setLoading(true);
      setError("");
      
      console.log("=".repeat(50));
      console.log("🧪 TESTING GOOGLE LOGIN BACKEND");
      console.log("=".repeat(50));
      
      const testToken = ""
      console.log("📤 Sending token to backend...");
      console.log("Token (first 50 chars):", testToken.substring(0, 50) + "...");
      
      const response = await API.post('google-login/', {
        token: testToken
      });
      
      console.log("✅ TEST SUCCESSFUL!");
      console.log("📦 Response:", response.data);
      
      alert("✅ Test successful! Check console for details.");
      
      // If login successful, you can even auto-login with the response
      if (response.data.user) {
        const userData = {
          username: response.data.user.username || response.data.username,
          name: response.data.user.name || response.data.name,
          email: response.data.user.email || response.data.email,
          role: response.data.user.role || response.data.role || "viewer",
          user_id: response.data.user.user_id || response.data.user_id,
        };
        authLogin(userData);
        navigate("/dashboard");
      }
      
    } catch (error) {
      console.error("❌ TEST FAILED!");
      console.error("Error:", error);
      
      if (error.response) {
        console.error("Status:", error.response.status);
        console.error("Data:", error.response.data);
        console.error("Headers:", error.response.headers);
        
        let errorMessage = `Error ${error.response.status}: `;
        if (error.response.status === 400) {
          errorMessage += error.response.data.error || "Bad request - Check token format";
        } else if (error.response.status === 404) {
          errorMessage += "Endpoint not found - Check URL";
        } else if (error.response.status === 500) {
          errorMessage += "Server error - Check Django logs";
        } else {
          errorMessage += error.response.data.error || "Unknown error";
        }
        
        setError(errorMessage);
        alert(`❌ Test failed: ${errorMessage}`);
      } else if (error.request) {
        console.error("No response received");
        setError("No response from server - Is backend running?");
        alert("❌ Test failed: No response from server");
      } else {
        console.error("Error message:", error.message);
        setError(error.message);
        alert(`❌ Test failed: ${error.message}`);
      }
    } finally {
      setLoading(false);
    }
  };

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const togglePasswordVisibility = () => {
    setShowPassword(!showPassword);
  };

  const toggleNewPasswordVisibility = () => {
    setShowNewPassword(!showNewPassword);
  };

  const toggleConfirmNewPasswordVisibility = () => {
    setShowConfirmNewPassword(!showConfirmNewPassword);
  };

  // =========================
  // NORMAL LOGIN
  // =========================

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      const res = await API.post('login/', formData);
      
      console.log('Login response:', res.data);

      const userData = {
        username: res.data.user?.username || res.data.username,
        name: res.data.user?.full_name || res.data.user?.username || res.data.username,
        email: res.data.user?.email || res.data.email || "",
        is_admin: res.data.user?.is_admin || res.data.is_admin || false,
        role: res.data.user?.role || res.data.role || "viewer",
        user_id: res.data.user?.user_id || res.data.user_id,
      };

      authLogin(userData);
      navigate("/dashboard");
    } catch (err) {
      console.error('Login error:', err);
      setError(err.response?.data?.error || err.response?.data?.message || "Invalid username or password");
    } finally {
      setLoading(false);
    }
  };

  // =========================
  // GOOGLE LOGIN
  // =========================

  const googleLogin = useGoogleLogin({
    flow: "implicit",
    scope: "email profile openid",
    
    onSuccess: async (tokenResponse) => {
      console.log("✅ Google token received:", tokenResponse);
      
      setLoading(true);
      setError("");

      try {
        // Get user info from Google
        const googleRes = await fetch(
          "https://www.googleapis.com/oauth2/v3/userinfo",
          {
            headers: {
              Authorization: `Bearer ${tokenResponse.access_token}`,
            },
          }
        );

        if (!googleRes.ok) {
          throw new Error("Failed to fetch Google user info");
        }

        const googleUser = await googleRes.json();
        console.log("✅ Google user info:", googleUser);

        // Send to your backend
        const backendResponse = await API.post('google-login/', {
          token: tokenResponse.access_token,
        });

        console.log("✅ Backend response:", backendResponse.data);

        const responseData = backendResponse.data;
        const userData = {
          username: responseData.user?.username || responseData.username || googleUser.email.split('@')[0],
          name: responseData.user?.name || responseData.name || googleUser.name,
          email: responseData.user?.email || responseData.email || googleUser.email,
          role: responseData.user?.role || responseData.role || "viewer",
          user_id: responseData.user?.user_id || responseData.user_id,
          avatar: googleUser.picture,
        };

        authLogin(userData);
        navigate("/dashboard");
        
      } catch (err) {
        console.error("❌ Google login error:", err);
        console.error("Error response:", err.response?.data);
        
        if (err.response?.status === 404) {
          setError("Google login endpoint not found. Check backend URL configuration.");
        } else if (err.response?.status === 400) {
          setError(err.response?.data?.error || "Invalid request to backend");
        } else if (err.response?.status === 500) {
          setError("Backend server error. Check Django logs.");
        } else if (err.code === 'ECONNABORTED') {
          setError("Request timeout. Backend might be slow or down.");
        } else {
          setError(err.response?.data?.error || "Google login failed. Please try again.");
        }
      } finally {
        setLoading(false);
      }
    },

    onError: (errorResponse) => {
      console.error("❌ Google authentication error:", errorResponse);
      setError("Google authentication failed. Please check Google Cloud Console configuration.");
    },
  });

  // =========================
  // FORGOT PASSWORD
  // =========================

  const handleForgotPasswordClick = () => {
    setShowForgotPassword(true);
    setResetStep(1);
  };

  const handleBackToLogin = () => {
    setShowForgotPassword(false);
    setResetStep(1);
    setResetEmail("");
    setOtp("");
    setNewPassword("");
    setConfirmNewPassword("");
    setResetMessage("");
    setResetError("");
  };

  const handleSendOTP = async (e) => {
    e.preventDefault();
    setResetLoading(true);
    setResetError("");
    setResetMessage("");

    try {
      const res = await API.post('password-reset/send-otp/', {
        email: resetEmail,
      });

      if (res.data.success) {
        setResetMessage("OTP sent to email");
        setResetStep(2);
      }
    } catch (err) {
      console.error("OTP send error:", err);
      setResetError(err.response?.data?.error || "Failed to send OTP");
    } finally {
      setResetLoading(false);
    }
  };

  const handleVerifyOTP = async (e) => {
    e.preventDefault();
    setResetLoading(true);
    setResetError("");

    try {
      await API.post('verify-otp/', {
        email: resetEmail,
        otp: otp,
      });
      setResetStep(3);
    } catch (err) {
      console.error("OTP verify error:", err);
      setResetError(err.response?.data?.error || "Invalid OTP");
    } finally {
      setResetLoading(false);
    }
  };

  const handleResetPassword = async (e) => {
    e.preventDefault();

    if (newPassword !== confirmNewPassword) {
      setResetError("Passwords do not match");
      return;
    }

    try {
      await API.post('reset-password/', {
        email: resetEmail,
        new_password: newPassword,
      });

      setResetMessage("Password reset successful");
      
      setTimeout(() => {
        handleBackToLogin();
      }, 2000);
      
    } catch (err) {
      console.error("Password reset error:", err);
      setResetError(err.response?.data?.error || "Password reset failed");
    }
  };

  // =========================
  // UI
  // =========================

  return (
    <div className="auth-container">
      {/* Debug Info */}
      {debugInfo && (
        <div className="debug-info" style={{
          fontSize: '12px',
          textAlign: 'center',
          marginBottom: '10px',
          padding: '5px',
          backgroundColor: debugInfo.includes('✅') ? '#e8f5e8' : '#ffebee',
          color: debugInfo.includes('✅') ? '#2e7d32' : '#c62828',
          borderRadius: '4px'
        }}>
          {debugInfo}
        </div>
      )}

      {/* Test Button - Remove after testing */}
      <div style={{ 
        marginBottom: '20px', 
        textAlign: 'center',
        padding: '10px',
        backgroundColor: '#f0f0f0',
        borderRadius: '8px'
      }}>
        <button 
          onClick={testGoogleLoginBackend}
          disabled={loading}
          style={{
            background: '#4CAF50',
            color: 'white',
            padding: '10px 20px',
            border: 'none',
            borderRadius: '5px',
            cursor: 'pointer',
            fontSize: '14px',
            fontWeight: 'bold',
            opacity: loading ? 0.5 : 1
          }}
        >
          {loading ? 'Testing...' : '🧪 Test Google Login Backend'}
        </button>
        <p style={{ fontSize: '12px', margin: '5px 0 0', color: '#666' }}>
          Click to test backend with real Google token
        </p>
      </div>
      
      {!showForgotPassword ? (
        <form className="auth-box" onSubmit={handleSubmit}>
          <h2>Login</h2>

          <div className="input-group">
            <input
              type="text"
              name="username"
              placeholder="Username"
              required
              onChange={handleChange}
              value={formData.username}
            />
          </div>

          <div className="input-group password-group">
            <input
              type={showPassword ? "text" : "password"}
              name="password"
              placeholder="Password"
              required
              onChange={handleChange}
              value={formData.password}
            />
            <button
              type="button"
              className="password-toggle"
              onClick={togglePasswordVisibility}
            >
              {showPassword ? "Hide" : "Show"}
            </button>
          </div>

          <div className="forgot-password-link">
            <button
              type="button"
              className="link-button"
              onClick={handleForgotPasswordClick}
            >
              Forgot Password?
            </button>
          </div>

          <button type="submit" disabled={loading} className="login-btn">
            {loading ? "Logging in..." : "Login"}
          </button>

          <div className="divider">
            <span>OR</span>
          </div>

          <button
            type="button"
            className="google-login-btn"
            onClick={() => googleLogin()}
            disabled={loading}
          >
            <img 
              src="https://www.gstatic.com/firebasejs/ui/2.0.0/images/auth/google.svg" 
              alt="Google logo" 
              className="google-icon"
            />
            Login with Google
          </button>

          {error && <p className="error-message">{error}</p>}

          <p className="switch">
            New user? <Link to="/register">Register</Link>
          </p>
        </form>
      ) : (
        <div className="auth-box">
          <h2>Reset Password</h2>

          {resetStep === 1 && (
            <form onSubmit={handleSendOTP}>
              <input
                type="email"
                placeholder="Enter your email"
                value={resetEmail}
                onChange={(e) => setResetEmail(e.target.value)}
                required
              />
              <button type="submit" disabled={resetLoading}>
                {resetLoading ? "Sending..." : "Send OTP"}
              </button>
              {resetError && <p className="error-message">{resetError}</p>}
              {resetMessage && <p className="success-message">{resetMessage}</p>}
              <button type="button" onClick={handleBackToLogin} className="back-btn">
                Back to Login
              </button>
            </form>
          )}

          {resetStep === 2 && (
            <form onSubmit={handleVerifyOTP}>
              <input
                type="text"
                placeholder="Enter OTP"
                value={otp}
                onChange={(e) => setOtp(e.target.value)}
                required
                maxLength="6"
              />
              <button type="submit" disabled={resetLoading}>
                {resetLoading ? "Verifying..." : "Verify OTP"}
              </button>
              {resetError && <p className="error-message">{resetError}</p>}
              <button type="button" onClick={handleBackToLogin} className="back-btn">
                Back to Login
              </button>
            </form>
          )}

          {resetStep === 3 && (
            <form onSubmit={handleResetPassword}>
              <div className="input-group password-group">
                <input
                  type={showNewPassword ? "text" : "password"}
                  placeholder="New Password"
                  value={newPassword}
                  onChange={(e) => setNewPassword(e.target.value)}
                  required
                  minLength="8"
                />
                <button
                  type="button"
                  className="password-toggle"
                  onClick={toggleNewPasswordVisibility}
                >
                  {showNewPassword ? "Hide" : "Show"}
                </button>
              </div>
              
              <div className="input-group password-group">
                <input
                  type={showConfirmNewPassword ? "text" : "password"}
                  placeholder="Confirm New Password"
                  value={confirmNewPassword}
                  onChange={(e) => setConfirmNewPassword(e.target.value)}
                  required
                  minLength="8"
                />
                <button
                  type="button"
                  className="password-toggle"
                  onClick={toggleConfirmNewPasswordVisibility}
                >
                  {showConfirmNewPassword ? "Hide" : "Show"}
                </button>
              </div>
              
              <button type="submit">Reset Password</button>
              {resetError && <p className="error-message">{resetError}</p>}
              {resetMessage && <p className="success-message">{resetMessage}</p>}
              <button type="button" onClick={handleBackToLogin} className="back-btn">
                Back to Login
              </button>
            </form>
          )}
        </div>
      )}
    </div>
  );
};

export default Login;