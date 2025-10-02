import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import axios from 'axios';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { toast } from 'sonner';
import { Eye, EyeOff, CheckCircle2 } from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const LoginPage = ({ onLogin }) => {
  const [formData, setFormData] = useState({
    email: '',
    password: ''
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [showPassword, setShowPassword] = useState(false);

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
    // Clear error when user starts typing
    if (error) setError('');
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      const response = await axios.post(`${API}/auth/login`, formData);
      const { access_token, user } = response.data;
      
      onLogin(user, access_token);
    } catch (error) {
      console.error('Login error:', error);
      const errorMessage = error.response?.data?.detail || 'Login failed. Please try again.';
      setError(errorMessage);
      toast.error(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className=\"min-h-screen flex items-center justify-center bg-gradient-to-br from-slate-50 via-white to-slate-50 p-4\">\n      <div className=\"w-full max-w-md space-y-8 animate-slide-in\">\n        {/* Header */}\n        <div className=\"text-center space-y-2\">\n          <div className=\"flex justify-center mb-6\">\n            <div className=\"w-16 h-16 bg-gradient-to-br from-blue-500 to-blue-600 rounded-2xl flex items-center justify-center shadow-lg\">\n              <CheckCircle2 className=\"w-8 h-8 text-white\" />\n            </div>\n          </div>\n          <h1 className=\"text-3xl font-bold text-gray-900\">Welcome Back</h1>\n          <p className=\"text-gray-600\">Sign in to your account to continue</p>\n        </div>\n\n        {/* Login Form */}\n        <Card className=\"card-elevated shadow-xl border-0\">\n          <CardHeader className=\"space-y-1 text-center pb-4\">\n            <CardTitle className=\"text-2xl font-semibold\">Sign In</CardTitle>\n            <CardDescription className=\"text-gray-500\">\n              Enter your email and password to access your tasks\n            </CardDescription>\n          </CardHeader>\n          <CardContent>\n            <form onSubmit={handleSubmit} className=\"space-y-5\">\n              {error && (\n                <Alert className=\"border-red-200 bg-red-50\">\n                  <AlertDescription className=\"text-red-700\">\n                    {error}\n                  </AlertDescription>\n                </Alert>\n              )}\n\n              <div className=\"space-y-2\">\n                <Label htmlFor=\"email\" className=\"text-sm font-medium text-gray-700\">\n                  Email Address\n                </Label>\n                <Input\n                  id=\"email\"\n                  name=\"email\"\n                  type=\"email\"\n                  required\n                  value={formData.email}\n                  onChange={handleChange}\n                  placeholder=\"you@example.com\"\n                  className=\"input-modern h-12\"\n                  data-testid=\"login-email-input\"\n                />\n              </div>\n\n              <div className=\"space-y-2\">\n                <Label htmlFor=\"password\" className=\"text-sm font-medium text-gray-700\">\n                  Password\n                </Label>\n                <div className=\"relative\">\n                  <Input\n                    id=\"password\"\n                    name=\"password\"\n                    type={showPassword ? 'text' : 'password'}\n                    required\n                    value={formData.password}\n                    onChange={handleChange}\n                    placeholder=\"Enter your password\"\n                    className=\"input-modern h-12 pr-12\"\n                    data-testid=\"login-password-input\"\n                  />\n                  <button\n                    type=\"button\"\n                    onClick={() => setShowPassword(!showPassword)}\n                    className=\"absolute right-3 top-1/2 transform -translate-y-1/2 text-gray-400 hover:text-gray-600 focus:outline-none\"\n                    data-testid=\"toggle-password-visibility\"\n                  >\n                    {showPassword ? (\n                      <EyeOff className=\"w-5 h-5\" />\n                    ) : (\n                      <Eye className=\"w-5 h-5\" />\n                    )}\n                  </button>\n                </div>\n              </div>\n\n              <Button\n                type=\"submit\"\n                className=\"w-full h-12 bg-blue-600 hover:bg-blue-700 text-white font-medium rounded-lg btn-hover focus-ring\"\n                disabled={loading}\n                data-testid=\"login-submit-button\"\n              >\n                {loading ? (\n                  <div className=\"flex items-center justify-center space-x-2\">\n                    <div className=\"w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin\"></div>\n                    <span>Signing in...</span>\n                  </div>\n                ) : (\n                  'Sign In'\n                )}\n              </Button>\n            </form>\n\n            <div className=\"mt-6 text-center\">\n              <p className=\"text-sm text-gray-600\">\n                Don't have an account?{' '}\n                <Link\n                  to=\"/register\"\n                  className=\"font-medium text-blue-600 hover:text-blue-500 focus:outline-none focus:underline transition-colors\"\n                  data-testid=\"register-link\"\n                >\n                  Sign up here\n                </Link>\n              </p>\n            </div>\n          </CardContent>\n        </Card>\n\n        {/* Footer */}\n        <div className=\"text-center text-sm text-gray-500\">\n          <p>Secure task management for productivity enthusiasts</p>\n        </div>\n      </div>\n    </div>\n  );\n};\n\nexport default LoginPage;\n