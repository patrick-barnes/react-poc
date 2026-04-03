# React + Express + Sequelize Full-Stack POC

A complete full-stack learning POC demonstrating **React** (frontend) with **Node.js/Express** (backend), **Sequelize ORM**, and **Sequelize CLI database migrations**.

## Project Overview

This is a simple Todo application with:
- **Frontend**: React + Vite with Axios for API calls
- **Backend**: Express.js REST API
- **Database**: SQLite with Sequelize ORM
- **Migrations**: Sequelize CLI for schema versioning
- **Dev Tools**: Nodemon (backend), Vite dev server (frontend)

## Tech Stack

- **Frontend**: React 18, Vite, Axios, CSS
- **Backend**: Express.js, Sequelize 6, SQLite3
- **Database Migrations**: Sequelize CLI
- **Dev**: Nodemon, Concurrently

## Prerequisites

- **Node.js** v16+ (includes npm)

No additional system dependencies required.

## Project Structure

```
react-poc/
├── server/                          # Express backend
│   ├── config/
│   │   ├── database.js             # Sequelize config
│   │   └── config.json             # Sequelize CLI config
│   ├── models/
│   │   ├── Todo.js                 # Todo Sequelize model
│   │   └── index.js                # Model exports
│   ├── routes/
│   │   └── todos.js                # Todo CRUD routes
│   ├── migrations/
│   │   └── 20260403180000-create-todos.js  # Create todos table
│   ├── .sequelizerc                # Sequelize CLI config paths
│   ├── index.js                    # Express app entry
│   └── package.json
├── client/                          # React frontend
│   ├── src/
│   │   ├── App.jsx                 # Main App component
│   │   ├── main.jsx                # React entry
│   │   └── index.css               # Styles
│   ├── index.html                  # HTML template
│   ├── vite.config.js              # Vite config (API proxy)
│   └── package.json
├── package.json                    # Root scripts
└── README.md                       # This file
```

## Installation

### 1. Clone/Enter the repository

```bash
cd /home/pjbarnes/git/react-poc
```

### 2. Install dependencies

```bash
npm install
```

This runs the root `install` script which installs both server and client dependencies.

**Note:** If you encounter `sqlite3` native build errors on Windows/WSL, try:
```bash
cd server
npm install --build-from-source
```

Or use a prebuilt binary:
```bash
npm install sqlite3 --ignore-scripts
```

## Running the Project

### Option A: Run Both Server & Client Concurrently

From the root directory:
```bash
npm start
```

This runs:
- **Backend**: http://localhost:4000
- **Frontend**: http://localhost:5173 (Vite default)

The frontend proxies `/api/*` requests to the backend via Vite dev server config.

### Option B: Run Separately

**Terminal 1 - Backend:**
```bash
cd server
npm run dev
```
Server listens on `http://localhost:4000`

**Terminal 2 - Frontend:**
```bash
cd client
npm run dev
```
Frontend runs on `http://localhost:5173`

Both will auto-reload on file changes (live restart with nodemon + Vite HMR).

## Database Setup

### Running Migrations with Sequelize CLI

Before first run, apply Sequelize migrations:

```bash
cd server
npm run db:migrate
```

This creates the `todos` table based on `migrations/20260403180000-create-todos.js`.

### Undo Migrations

To roll back the last migration:

```bash
npm run db:migrate:undo
```

To roll back all migrations:

```bash
npm run db:migrate:undo:all
```

### Auto-Create Fallback (Development)

The app includes a fallback: `server/index.js` calls `sequelize.sync()` on startup, which auto-creates tables if migrations haven't been run. This is for development convenience only — use migrations in production.

## API Endpoints

All endpoints return JSON and are prefixed with `/api`.

### GET `/api/todos`
Fetch all todos.

**Response:**
```json
[
  { "id": 1, "title": "Learn React", "completed": false, "created_at": "2026-04-03T...", "updated_at": "2026-04-03T..." },
  { "id": 2, "title": "Build API", "completed": true, "created_at": "2026-04-03T...", "updated_at": "2026-04-03T..." }
]
```

### GET `/api/todos/:id`
Fetch a single todo by ID.

### POST `/api/todos`
Create a new todo.

**Request body:**
```json
{ "title": "New todo" }
```

**Response:** Created todo object (201 Created).

### PUT `/api/todos/:id`
Update a todo's title or completion status.

**Request body:**
```json
{ "title": "Updated title", "completed": true }
```

**Response:** Updated todo object.

### DELETE `/api/todos/:id`
Delete a todo.

**Response:** 204 No Content.

## Available Scripts

### Root

```bash
npm install        # Install server + client deps
npm start          # Run both server & client concurrently
npm run start:server  # Run server only
npm run start:client  # Run client only
```

### Server

```bash
npm run dev        # Start backend with Nodemon (auto-restart)
npm run start      # Start backend (no auto-restart)
npm run db:migrate       # Run pending migrations
npm run db:migrate:undo  # Undo last migration
npm run db:seed:all      # Run all seeders (if created)
npm run db:seed:undo:all # Undo all seeders
```

### Client

```bash
npm run dev        # Run Vite dev server (http://localhost:5173)
npm run build      # Build for production (creates `dist/` folder)
npm run preview    # Preview production build locally
```

## Learning Points

This project demonstrates key React and backend patterns:

### React (`client/src/App.jsx`)
- **Hooks**: `useState` for state management, `useEffect` for side effects
- **API Integration**: `axios` for HTTP requests
- **Component Rendering**: Conditional rendering, list rendering with `.map()`
- **Event Handlers**: `onClick`, `onChange` for user interactions
- **Styling**: CSS classes with `className`

### Express Backend (`server/routes/todos.js`)
- **RESTful Routes**: GET, POST, PUT, DELETE
- **Error Handling**: 404, 400 responses
- **CORS**: Cross-origin requests enabled

### Sequelize ORM (`server/models/Todo.js`)
- **Model Definition**: Define schema, data types, defaults
- **Timestamps**: Auto `created_at`, `updated_at`
- **Async/Await**: Promise-based queries

### Sequelize CLI Migrations (`server/migrations/`)
- **Version Control**: Track schema changes with up/down functions
- **Rollback Support**: Undo migrations to previous states
- **Integration**: Works seamlessly with Sequelize models
- **Common Node.js Pattern**: Best practice for database version control in Node

## Troubleshooting

### "Cannot find module 'sqlite3'"

**Solution 1:** Install build tools:
```bash
sudo apt-get install build-essential python3  # Linux
```

**Solution 2:** Use pre-built binary:
```bash
cd server
npm install --ignore-scripts
```

Then set `NODE_SKIP_PLATFORM_CHECK=1` if needed.

### "UNC paths not supported" (Windows/WSL)

**Solution:** Run commands from WSL bash, not Windows CMD:
```bash
# Use WSL:
wsl
cd /home/pjbarnes/git/react-poc
npm install
```

Not from Windows PowerShell or CMD.

### Port already in use (4000 or 5173)

**For backend (4000):**
```bash
PORT=5000 npm run dev
```

**For frontend (5173):**
```bash
cd client
npm run dev -- --port 5174
```

### API calls failing (404 or connection refused)

1. Ensure backend is running: `npm run dev` in `server/`
2. Check Vite proxy config: `client/vite.config.js` has `proxy: { '/api': 'http://localhost:4000' }`
3. Try direct request: `curl http://localhost:4000/api/todos`

### Migration not running

Ensure `.sequelizerc` is in the `server/` directory and `sequelize-cli` is installed:

```bash
cd server
npm install sequelize-cli --save-dev
npm run db:migrate
```

## Production Build

### Build Frontend

```bash
cd client
npm run build
```

Creates optimized `client/dist/` folder.

### Deploy Backend

The backend is ready for deployment as-is. For production:
1. Set `NODE_ENV=production`
2. Use a process manager (PM2, systemd, Docker)
3. Link frontend `dist/` as static assets in Express
4. Use a real database (PostgreSQL, MySQL) instead of SQLite

## Next Steps to Learn

- Add authentication (JWT login/register)
- Add tests (Jest, React Testing Library)
- Add form validation (frontend and backend)
- Deploy to cloud (Vercel, Heroku, AWS)
- Add WebSocket real-time updates
- Refactor to TypeScript

---

**Questions?** Check the inline comments in `server/index.js` and `client/src/App.jsx` for more details!
