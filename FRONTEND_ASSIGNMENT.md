# TaskFlow Frontend Assignment — React Integration

## Objective
Build a fully functional React frontend that integrates with the TaskFlow backend API. The app should support three user roles (Admin, Manager, Member) with role-based access control throughout.

---

## Tech Stack
- **React 18** with Vite
- **React Router v6** for routing
- **Axios** for API calls (with interceptors)
- **Context API** for auth state management
- **Any CSS framework** — Tailwind CSS, Material UI, or plain CSS

---

## Project Setup

```bash
npm create vite@latest taskflow-frontend -- --template react
cd taskflow-frontend
npm install react-router-dom axios
```

### Required Folder Structure
```
src/
  api/          # axios instance + all API call functions
  context/      # AuthContext
  components/   # reusable UI components
  pages/        # one file per route
  hooks/        # custom hooks
```

### API Base URL
```
http://localhost:8000
```

All protected routes must send:
```
Authorization: Bearer <token>
```

---

## Pages & Features

### 1. `/login` — Login Page
- Email + password form
- `POST /auth/login` → save token to `localStorage`
- On success → redirect to `/dashboard`
- On failure → show `"Incorrect email or password"`
- If already logged in → redirect away from login page

---

### 2. `/dashboard` — Dashboard
- `GET /auth/me` → display logged-in user's name and role
- Summary cards:
  - Total Projects
  - My Tasks
  - Tasks Done
- Role-based greeting (Admin / Manager / Member view)

---

### 3. `/projects` — Projects List
- `GET /projects` → display as cards
- Each card shows: title, status badge, category, deadline
- **Manager only** → show "Create Project" button
- Click a card → navigate to `/projects/:id`

---

### 4. `/projects/new` — Create Project *(Manager only)*
- Form fields:
  - Title
  - Description
  - Category → dropdown populated from `GET /categories`
  - Status → (`active` / `on_hold` / `completed` / `archived`)
  - Deadline → date picker
- Submit → `POST /projects`
- On success → redirect to the newly created project

---

### 5. `/projects/:id` — Project Detail
- Display full project info
- Member list with:
  - **Add Member** → `POST /projects/:id/members` *(Manager, own projects only)*
  - **Remove Member** → `DELETE /projects/:id/members/:userId` *(Manager, own projects only)*
- Task list → `GET /projects/:id/tasks`
  - Each row: title, priority badge, status, assignee name
- **Manager only** → "Create Task" button (modal or new page)

---

### 6. `/tasks/:id` — Task Detail
- Display: title, description, priority, due date, assigned user
- **Status Update:**
  - Admin / Manager → free dropdown with all statuses
  - Member → can only move **forward** one step at a time
  - Flow: `todo` → `in_progress` → `in_review` → `done`
  - `PATCH /tasks/:id/status`
- **Comments Section:**
  - List comments → `GET /tasks/:id/comments`
  - Add comment form → `POST /tasks/:id/comments`
  - Delete button → `DELETE /comments/:id`
    - Members can only delete their own comments
    - Admin can delete any comment

---

### 7. `/my-tasks` — My Tasks
- `GET /tasks/my-tasks`
- Group tasks into columns by status:
  - TODO | IN PROGRESS | IN REVIEW | DONE
- Click a task → navigate to `/tasks/:id`

---

### 8. `/users` — User Management *(Admin only)*
- `GET /users` → display all users in a table
- Create user form:
  - Name, Email, Password, Role (`admin` / `manager` / `member`)
  - `POST /users`
- Deactivate button → `DELETE /users/:id`
  - Admin cannot deactivate themselves

---

## Technical Requirements

### Authentication & Routing

Create an `AuthContext` that stores:
```js
{ user, token, login(), logout() }
```

- **`ProtectedRoute`** component → redirects to `/login` if no token found
- **`RoleGuard`** component → renders a 403 screen if the user's role is not permitted
- Token must persist on page refresh (read from `localStorage` on app load)

---

### Axios Setup (`src/api/axios.js`)

```js
// Request interceptor — attach token to every request
// Response interceptor — on 401, call logout() and redirect to /login
```

Both interceptors are **required**.

---

### Role-Based Access Rules

| Action | Admin | Manager | Member |
|--------|-------|---------|--------|
| See all projects | Yes | Yes | Own only |
| Create project | No | Yes | No |
| Add / remove members | No | Yes (own projects) | No |
| Create / edit tasks | No | Yes | No |
| Update task status | Yes | Yes | Forward only |
| Manage users | Yes | No | No |
| Add comments | Yes | Yes | Yes |
| Delete others' comments | Yes | No | No |

---

### UX Requirements

- Show a **loading spinner** on every async call
- Display **meaningful error messages** using the `detail` field from API responses
- **Disable submit buttons** while a request is in flight
- Show **empty states** when lists are empty (e.g. "No tasks yet")

---

## Enums Reference

```
Roles:          admin | manager | member
Project Status: active | on_hold | completed | archived
Task Status:    todo | in_progress | in_review | done
Task Priority:  low | medium | high | critical
```

---

## Test Credentials

Run these scripts from the backend project before starting:

```bash
python scripts/create_admin.py
python scripts/seed_categories.py
```

Default admin: `admin@taskflow.com` / `admin123`

Create a manager and member user via the `/users` API after logging in as admin.

---

## Bonus (Optional)

- Kanban drag-and-drop board for task statuses
- Filter / search tasks by priority or status
- Responsive / mobile-friendly layout

---

## Submission Checklist

- [ ] Login works correctly for all 3 roles
- [ ] Role-based UI shows/hides elements correctly
- [ ] All CRUD operations functional end-to-end
- [ ] Token persists on page refresh
- [ ] 401 response auto-logs out the user
- [ ] No hardcoded user IDs or roles in business logic
- [ ] Axios request + response interceptors in place
- [ ] Loading, empty, and error states handled on all pages
