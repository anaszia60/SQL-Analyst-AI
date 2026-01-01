# 🚀 Deploy to Streamlit Cloud - Step by Step

## ✅ Prerequisites

- [x] Code pushed to GitHub: https://github.com/anaszia60/SQL-Analyst-AI
- [x] Gemini API key ready

## 📝 Deployment Steps

### 1. Go to Streamlit Cloud

Visit: **https://streamlit.io/cloud**

### 2. Sign in with GitHub

- Click "Sign in with GitHub"
- Authorize Streamlit

### 3. Create New App

- Click "New app" button
- Select your repository: `anaszia60/SQL-Analyst-AI`
- Branch: `main`
- Main file path: `streamlit_app.py`

### 4. Add Secrets (IMPORTANT!)

Before deploying, click "Advanced settings" and add your API key:

```toml
GEMINI_API_KEY = "your_actual_gemini_api_key_here"
```

### 5. Deploy!

- Click "Deploy!"
- Wait 2-3 minutes for deployment
- Your app will be live at: `https://your-app-name.streamlit.app`

## 🎯 Your App URL

After deployment, you'll get a URL like:
```
https://sql-analyst-ai-anaszia60.streamlit.app
```

## 🔧 Update Your App

To update after making changes:

```bash
git add .
git commit -m "Update app"
git push origin main
```

Streamlit Cloud will auto-deploy the changes!

## 📊 Monitor Your App

- View logs in Streamlit Cloud dashboard
- Check app analytics
- Manage secrets
- Restart app if needed

## 🎉 That's It!

Your SQL Analyst AI is now live and accessible to anyone with the link!

---

**GitHub Repo**: https://github.com/anaszia60/SQL-Analyst-AI
**Demo Video**: https://www.loom.com/share/46a0d0d47afb4b52aa0943b20a124304
