# Discovery Guide — Framework-Specific Patterns

Where to find roles, routes, actions, and schema in each major web framework.

---

## Next.js (App Router — v13+)

**Roles & Auth:**
- `middleware.ts` or `proxy.ts` — route protection, role checks, redirects
- `app/(auth)/` — login, signup, forgot-password flows
- Layout files (`layout.tsx`) — server-side auth guards, `getUser()` calls
- Supabase RLS policies in `supabase/migrations/` — `USING` clauses define who sees what
- Look for role enums: `CHECK (role IN ('admin', 'manager', 'viewer'))`

**Routes & Pages:**
- `app/` directory tree = the route structure
- Route groups `(admin)`, `(dashboard)`, `(public)` hint at role-based sections
- `page.tsx` files are the actual screens
- `layout.tsx` files often contain sidebar/navigation — read these first
- Dynamic routes `[id]` indicate detail/edit pages for an entity

**Actions & Mutations:**
- `src/actions/` — Server Actions with `'use server'` (the primary mutation pattern)
- `app/api/` — API routes for external integrations or special cases
- Look for `revalidatePath()` calls — they indicate what page shows updated data

**Navigation:**
- Sidebar component (often in `components/sidebar.tsx` or `layout.tsx`)
- Look for arrays of nav items with `href`, `label`, `icon` — this IS the user's mental model

**Forms & UI:**
- Page components contain forms (React Hook Form + Zod is common)
- Dialog/modal components for create/edit flows
- Look for `z.object({...})` schemas — they define every field and validation rule
- `required()`, `min()`, `max()`, `email()` — all become training doc notes

---

## Next.js (Pages Router — v12 and earlier)

**Roles & Auth:**
- `middleware.ts` — centralized route protection
- `_app.tsx` — global auth wrapper
- `pages/api/auth/` — NextAuth.js or custom auth endpoints
- HOCs like `withAuth()`, `withRole()` wrapping page components

**Routes & Pages:**
- `pages/` directory = route structure (file-based routing)
- `pages/api/` = API routes (mutation endpoints)
- `pages/admin/`, `pages/dashboard/` — role-segmented sections

**Actions:**
- `pages/api/` routes handle mutations via POST/PUT/DELETE
- `getServerSideProps` — data fetching with auth checks (shows what data each page loads)

---

## React + Express / Node Backend

**Roles & Auth:**
- Backend: Express middleware in `middleware/auth.js`, `middleware/roles.js`
- JWT payload often contains `role` field
- Frontend: route guards in React Router config, `ProtectedRoute` components
- Backend role checks: `requireRole('admin')`, `checkPermission('edit_users')`

**Routes & Pages:**
- React Router config (usually `App.tsx`, `routes.tsx`, or `router/`)
- Express routes in `routes/` or `controllers/`

**Actions:**
- Express controllers (CRUD operations)
- Frontend API calls (usually in `services/`, `api/`, or `hooks/`)

---

## Vue / Nuxt

**Roles & Auth:**
- Nuxt: `middleware/` directory, `plugins/auth.ts`
- Vue Router: `router/index.ts` with `beforeEach` guards and `meta.roles`
- Pinia/Vuex stores for auth state

**Routes & Pages:**
- Nuxt: `pages/` directory (file-based like Next.js)
- Vue: `router/index.ts` route definitions
- Nested routes → nested layouts

**Actions:**
- Nuxt: `server/api/` (Nitro endpoints)
- Vue: Composables/services calling backend API
- Pinia actions for state mutations

---

## Laravel (PHP)

**Roles & Auth:**
- `app/Http/Middleware/` — auth guards, role middleware
- `app/Policies/` — authorization policies (per-model: who can create, view, update, delete)
- `app/Models/User.php` — `hasRole()`, `hasPermission()` methods
- Spatie laravel-permission package is very common: check `config/permission.php`

**Routes & Pages:**
- `routes/web.php` — all web routes (the most important file)
- `routes/api.php` — API routes
- Route groups with middleware: `->middleware(['auth', 'role:admin'])`
- Blade views in `resources/views/` — the actual UI
- If using Inertia.js: Vue/React components in `resources/js/Pages/`

**Actions:**
- Controllers in `app/Http/Controllers/`
- Form Requests in `app/Http/Requests/` — validation rules (field names + constraints)
- Resource controllers follow CRUD convention: index, create, store, show, edit, update, destroy

**Schema:**
- `database/migrations/` — all tables and columns
- `database/seeders/` — default data, roles, permissions

---

## Django (Python)

**Roles & Auth:**
- `@login_required`, `@permission_required` decorators on views
- `django.contrib.auth` Groups and Permissions
- Custom permissions in model `Meta.permissions`
- `django-guardian` for object-level permissions

**Routes & Pages:**
- `urls.py` files (project-level and app-level)
- `admin.py` — Django Admin interface config (often the admin's main tool)
- Templates in `templates/`

**Actions:**
- Views in `views.py` — function-based or class-based (ListViews, CreateViews, etc.)
- DRF ViewSets/Serializers for API (shows fields, validation)
- Forms in `forms.py` — field definitions and validation

**Schema:**
- `models.py` — the definitive source of truth
- `choices=` fields reveal enums and state machines
- `ForeignKey`, `ManyToManyField` reveal relationships

---

## Ruby on Rails

**Roles & Auth:**
- Devise gem for authentication
- Pundit policies (`app/policies/`) or CanCanCan abilities (`app/models/ability.rb`)
- `before_action :authenticate_user!` in controllers

**Routes & Pages:**
- `config/routes.rb` — the entire route map (`rails routes` command shows expanded version)
- `resources :users` generates standard CRUD routes
- Namespaces: `namespace :admin do ... end`

**Actions:**
- Controllers in `app/controllers/` — CRUD actions (index, new, create, show, edit, update, destroy)
- Strong parameters (`params.require(:user).permit(...)`) reveal field names

**Schema:**
- `db/migrate/` — migration files
- `db/schema.rb` — compiled schema (read this first, it's the full picture)
- `app/models/` — validations, associations, enums

---

## Universal Patterns

Regardless of framework, always check:

1. **Database enums / CHECK constraints** — they reveal workflows and state machines
2. **Navigation/sidebar components** — the user's mental model of the system
3. **Role definitions** — whether in code, database, or config
4. **Form validation** — required fields, formats, min/max (become training notes)
5. **Error handling** — catch blocks, flash messages, toasts (become troubleshooting entries)
6. **Multi-tenancy patterns** — org_id filters, tenant isolation (context for "you only see your data")
7. **File uploads** — size limits, accepted types (important for SOPs that involve uploads)
8. **Email/notification triggers** — "when X happens, an email is sent to Y" is useful training context
