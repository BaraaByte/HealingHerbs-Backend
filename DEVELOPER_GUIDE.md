## 🌍 Developer Guide - Using the Bilingual System

### Quick Reference

#### 1. Access Translations in Any Component

```jsx
import { useLanguage } from '../context/LanguageContext';

export function MyComponent() {
  const { t, language, toggleLanguage } = useLanguage();
  
  return (
    <div>
      <h1>{t('recipes')}</h1>
      <button onClick={toggleLanguage}>
        {language === 'ar' ? 'English' : 'العربية'}
      </button>
    </div>
  );
}
```

---

#### 2. Add New Translations

**File:** `frontend/src/i18n/translations.js`

```js
export const translations = {
  ar: {
    myNewKey: 'قيمة عربية جديدة',
  },
  en: {
    myNewKey: 'My new English value',
  }
};
```

Then use in component:
```jsx
<p>{t('myNewKey')}</p>
```

---

#### 3. RTL/LTR CSS Support

```css
/* Default (LTR - English) */
.my-element {
  text-align: left;
  margin-left: 1rem;
  padding-right: 0.5rem;
}

/* RTL Support (Arabic) */
[dir="rtl"] .my-element {
  text-align: right;
  margin-right: 1rem;  /* Swap left/right */
  padding-left: 0.5rem; /* Swap left/right */
}
```

---

#### 4. Conditional Content Based on Language

```jsx
import { useLanguage } from '../context/LanguageContext';

export function MyComponent() {
  const { language } = useLanguage();
  
  return (
    <div>
      {language === 'ar' ? (
        <div>محتوى عربي فقط</div>
      ) : (
        <div>English only content</div>
      )}
    </div>
  );
}
```

---

#### 5. Authentication Guards

```jsx
import { useAuth } from '../hooks';
import { useNavigate } from 'react-router-dom';
import SignInPrompt from './common/SignInPrompt';
import { useLanguage } from '../context/LanguageContext';

export function ContentCreation() {
  const { user } = useAuth();
  const { t } = useLanguage();
  const navigate = useNavigate();
  
  const handleCreate = () => {
    if (!user) {
      navigate('/login');
      return;
    }
    // Create logic here
  };
  
  return (
    <>
      {!user && <SignInPrompt message={t('signInRequired')} />}
      <button onClick={handleCreate}>{t('addRecipe')}</button>
    </>
  );
}
```

---

#### 6. Pagination with Language Support

```jsx
import { usePagination } from '../hooks';
import { useLanguage } from '../context/LanguageContext';

export function PaginatedList() {
  const { page, goToNextPage, goToPreviousPage } = usePagination();
  const { language } = useLanguage();
  
  return (
    <div className="pagination">
      <button onClick={goToPreviousPage}>
        {language === 'ar' ? '→' : '←'}
      </button>
      <span>Page {page}</span>
      <button onClick={goToNextPage}>
        {language === 'ar' ? '←' : '→'}
      </button>
    </div>
  );
}
```

---

#### 7. Data Fetching with useApi

```jsx
import { useApi } from '../hooks';
import { useLanguage } from '../context/LanguageContext';

export function RecipesList() {
  const { t } = useLanguage();
  const { data, loading, error, refetch } = useApi(
    '/community/recipes?page=1&per_page=10'
  );
  
  if (loading) return <div>{t('loading')}</div>;
  if (error) return <div>{t('error')}: {error}</div>;
  
  return (
    <div>
      {data?.data?.map(recipe => (
        <div key={recipe.id}>{recipe.title}</div>
      ))}
      <button onClick={refetch}>{t('refresh')}</button>
    </div>
  );
}
```

---

### 🏗️ Architecture Overview

```
App.jsx
├── LanguageProvider (sets up language context)
│   ├── useLanguage() → access language state
│   └── localStorage → persist preference
├── UserContextProvider (authentication)
│   ├── useAuth() → access user state
│   └── token → JWT authentication
└── Routes
    ├── /recipes → RecipesPage (with auth guards)
    ├── /questions → QuestionsPage (with auth guards)
    ├── /login → Login
    └── /register → Register
```

---

### 🔌 Available Hooks

#### `useLanguage()`
```jsx
const { t, language, setLanguage, toggleLanguage } = useLanguage();
// t(key) - translate function
// language - current language ('ar' or 'en')
// setLanguage(lang) - set specific language
// toggleLanguage() - toggle between ar/en
```

#### `useAuth()`
```jsx
const { user, token, isAuthenticated, logout } = useAuth();
// user - current user object
// token - JWT token
// isAuthenticated - boolean
// logout() - sign out user
```

#### `useApi(url, options)`
```jsx
const { data, loading, error, refetch } = useApi(
  '/endpoint',
  { skip: false }
);
```

#### `usePagination(initialPage, itemsPerPage)`
```jsx
const { 
  page, 
  perPage, 
  goToNextPage, 
  goToPreviousPage, 
  goToPage,
  setItemsPerPage
} = usePagination(1, 10);
```

---

### 🎨 Styling Best Practices

**1. Use CSS Variables for Colors**
```css
:root {
  --primary-gradient: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  --text-primary: #333;
  --text-secondary: #666;
}

.my-button {
  background: var(--primary-gradient);
}
```

**2. RTL-Friendly Margins/Padding**
```css
/* Instead of: margin-left: 1rem */
/* Use: */
.my-element {
  margin-inline-start: 1rem; /* Works for both RTL/LTR */
}
```

**3. Flexbox for Direction-Aware Layout**
```css
.container {
  display: flex;
  justify-content: space-between;
  /* Automatically reverses in RTL */
}
```

---

### ⚠️ Common Pitfalls

❌ **DON'T:**
```jsx
// Hardcoded text
<button>Add Recipe</button>

// Only English
<h1>Hello User</h1>

// No RTL support
<div style={{ textAlign: 'left' }}>
```

✅ **DO:**
```jsx
// Use translations
<button>{t('addRecipe')}</button>

// Check language context
<h1>{t('greeting')}</h1>

// Use CSS for RTL
<div className="content">
  {/* CSS handles RTL */}
</div>
```

---

### 🚀 Workflow Example

Creating a new bilingual feature:

**1. Define translations** in `translations.js`:
```js
ar: { newFeature: 'ميزة جديدة' },
en: { newFeature: 'New Feature' }
```

**2. Create component** with language support:
```jsx
export function NewFeature() {
  const { t, language } = useLanguage();
  return <div>{t('newFeature')}</div>;
}
```

**3. Add RTL CSS** in component stylesheet:
```css
[dir="rtl"] .new-feature {
  text-align: right;
}
```

**4. Add auth check** if needed:
```jsx
const { user } = useAuth();
if (!user) return <SignInPrompt />;
```

**5. Test** in both languages and logged in/out states ✅

---

### 📞 Support

- Translations: Edit `frontend/src/i18n/translations.js`
- Language Context: `frontend/src/context/LanguageContext.jsx`
- Questions? Check `BILINGUAL_UI_SETUP.md` and `TESTING_GUIDE.md`

Happy coding! 🎉
