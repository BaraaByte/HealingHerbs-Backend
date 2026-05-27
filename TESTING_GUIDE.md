## 🧪 Testing Guide - Bilingual UI & Authentication

### 🚀 Starting the Application

**Backend:**
```bash
cd backend
python startServer.py
# Server runs on http://localhost:5000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
# App runs on http://localhost:5173 (or shown in terminal)
```

---

## ✅ Test Cases

### 1️⃣ **Language Switching (Arabic/English)**

**Test Steps:**
1. Open the app at `http://localhost:5173`
2. Look at the top-right header - you should see "English" button
3. Click the language switcher button
4. Verify:
   - ✅ Page direction changes to RTL (right-to-left)
   - ✅ Button now shows "العربية" (Arabic)
   - ✅ Navigation links are in Arabic
   - ✅ All text is in Arabic

**Expected Result:** Language switches smoothly with RTL support

---

### 2️⃣ **Language Persistence**

**Test Steps:**
1. Switch to English
2. Refresh the page (`F5`)
3. Verify language is still English

**Then:**
1. Switch to Arabic
2. Close the browser tab/window
3. Reopen the app
4. Verify language is still Arabic

**Expected Result:** Language preference is saved in localStorage

---

### 3️⃣ **Guest User - View Only (No Sign-In)**

**Test Steps:**
1. Open the app **without logging in**
2. Click "الوصفات" (Recipes) or "Recipes"
3. Verify:
   - ✅ **Sign-in prompt appears** with message
   - ✅ "Add Recipe" button is visible but possibly disabled
   - ✅ Can **view existing recipes** in the grid
   - ✅ Cannot create a recipe

4. Click "Recipes" > "Add Recipe" button
5. Verify:
   - ✅ Redirects to `/login`
   - ✅ Sign-in page appears

**Expected Result:** Guests can view but cannot post

---

### 4️⃣ **Authenticated User - Can Post**

**Test Steps:**

**Step A: Sign Up**
1. Click "Sign Up" button (or go to `/register`)
2. Fill in the form:
   - Username: `testuser1`
   - Email: `test@example.com`
   - Password: `Test123!@#`
3. Submit and verify you're logged in

**Step B: Create Recipe**
1. Click "Add Recipe" button
2. Verify:
   - ✅ Form loads (not redirected)
   - ✅ No sign-in prompt appears
   - ✅ Can see recipe form fields

3. Fill the form and submit
4. Verify recipe appears in the list

**Step C: Create Question**
1. Click "Ask Question" button
2. Verify:
   - ✅ Question form loads
   - ✅ Can submit question

**Expected Result:** Authenticated users can create content

---

### 5️⃣ **Arabic UI Elements**

**Test Steps:**
1. Switch to Arabic (`العربية` button)
2. Navigate through:
   - Header navigation
   - Recipe/Question pages
   - Sign-in prompts
   - Button labels

**Verify RTL Layout:**
1. ✅ Text is aligned right in Arabic mode
2. ✅ Arrows in pagination point correctly (← for RTL, → for LTR)
3. ✅ Language switcher is in correct position
4. ✅ Sign-in buttons are properly aligned

**Expected Result:** Full Arabic support with proper RTL layout

---

### 6️⃣ **API Integration Tests**

**Test Getting Recipes:**
```bash
curl -X GET http://localhost:5000/api/v1/community/recipes
```

**Test Creating Recipe (with auth):**
```bash
# First login to get token
curl -X POST http://localhost:5000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser1","password":"Test123!@#"}'

# Use the token to create recipe
curl -X POST http://localhost:5000/api/v1/community/recipes \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title":"Herbal Tea Recipe",
    "description":"Healthy tea",
    "ingredients":["herb1","herb2"],
    "instructions":"Mix and brew"
  }'
```

---

### 🔧 Common Test Scenarios

#### Scenario 1: New User Flow
```
1. Open app (guest) → Language in Arabic
2. Click "Add Recipe" → Redirect to login
3. Sign up
4. Click "Add Recipe" → Form opens
5. Create recipe
6. Switch to English
7. See recipe in English UI
```

#### Scenario 2: Returning User
```
1. Open app
2. Language is Arabic (from previous session)
3. Login
4. Create content
5. Switch language to English
6. See content in English
7. Close app
8. Reopen → Language still English ✅
```

#### Scenario 3: Mobile Experience
```
1. Open DevTools (F12)
2. Toggle device toolbar (mobile view)
3. Language switch button appears ✅
4. Navigation is responsive ✅
5. Sign-in prompt is readable ✅
6. Recipes grid becomes single column ✅
```

---

## 📊 Testing Checklist

### Frontend Features
- [ ] Language toggle works
- [ ] Language persists on refresh
- [ ] RTL/LTR applies correctly
- [ ] Sign-in prompt appears for guests
- [ ] Authenticated users can post
- [ ] Sign-out works
- [ ] Navigation links work
- [ ] Mobile responsive
- [ ] No console errors

### Backend Integration
- [ ] GET `/api/v1/community/recipes` returns data
- [ ] POST `/api/v1/community/recipes` requires `@token_required`
- [ ] GET `/api/v1/community/questions` returns data
- [ ] POST `/api/v1/community/questions` requires `@token_required`
- [ ] Authentication token is sent in headers
- [ ] 401 error for unauthorized POST attempts

### User Experience
- [ ] Arabic text displays correctly
- [ ] English text displays correctly
- [ ] No broken links
- [ ] No console errors
- [ ] Smooth transitions
- [ ] Loading states appear
- [ ] Error messages are clear

---

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| Language not changing | Clear localStorage and refresh |
| Components not showing | Check console for import errors |
| API returns 401 | Token might be expired, try logging out and in |
| RTL not applied | Check if `document.documentElement.dir` is set |
| Hooks not found | Run `npm install` again in frontend folder |

---

## 📁 File Structure Reference

All new files are located in:
```
frontend/src/
├── i18n/translations.js
├── context/LanguageContext.jsx
├── components/
│   ├── Header.jsx
│   ├── common/LanguageSwitcher.*
│   ├── common/SignInPrompt.*
│   └── Community/RecipesPage.*
├── hooks/useAuth.js
├── hooks/useApi.js
└── hooks/usePagination.js
```

---

## ✨ Expected Behavior Summary

| Action | Guest | Authenticated |
|--------|-------|----------------|
| View recipes | ✅ Yes | ✅ Yes |
| Create recipe | ❌ Redirected to login | ✅ Yes |
| View questions | ✅ Yes | ✅ Yes |
| Ask question | ❌ Redirected to login | ✅ Yes |
| Switch language | ✅ Yes | ✅ Yes |
| Persist language | ✅ Yes | ✅ Yes |

---

Happy Testing! 🚀
