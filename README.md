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

## Install dependencies

`npm install`

## Run the project

**Terminal 1 - Backend:**
`npm run dev` from the `server` folder

**Terminal 2 - Frontend:**
`npm run dev` from the `client` folder

Note:
- **Backend** listens on `http://localhost:4000`
- **Frontend** listens on `http://localhost:5173`
- Both backend and frontend will auto-reload on file changes


## Testing

This project includes comprehensive unit tests for the React frontend using Jest and React Testing Library.

### Running Tests

```bash
cd client
npm run test        # Run all tests once
npm run test:watch  # Run tests in watch mode (re-runs on file changes)
npm run test:coverage # Run tests with coverage report
```

### Test Coverage

The test suite covers:
- Component rendering and user interactions
- API integration with mocked axios calls
- Error handling and loading states
- Form validation and state management

Tests are located in `client/src/App.test.jsx` and mock external dependencies for reliable, fast testing.

## More information

See:
- [Project Structure](./doc/PROJECT-STRUCTURE.md)
- [Database Setup](./doc/DATABASE-SETUP.md)
- [API Endpoints](./doc/API-ENDPOINTS.md)
- [Available Scripts](./doc/SCRIPTS.md)
- [Troubleshooting](./doc/TROUBLESHOOTING.md)
- [Production Build](./doc/PRODUCTION-BUILD.md)


## Learning Points

This project demonstrates key React and backend patterns:

### React (`client/src/App.jsx`)
- **Hooks**: `useState` for state management, `useEffect` for side effects
- **API Integration**: `axios` for HTTP requests
- **Component Rendering**: Conditional rendering, list rendering with `.map()`
- **Event Handlers**: `onClick`, `onChange` for user interactions
- **Styling**: CSS classes with `className`

### Testing (`client/src/App.test.jsx`)
- **Jest**: Test runner with mocking capabilities
- **React Testing Library**: User-focused component testing
- **Async Testing**: Handling API calls and state updates
- **Mocking**: Isolating components from external dependencies
- **Test Organization**: `describe` blocks and `test` cases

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


## Next Steps to Learn

- Add tests (Jest, React Testing Library)
- Add form validation (frontend and backend)
- Refactor to TypeScript
- Deploy to cloud (Vercel, Heroku, AWS)
- Add WebSocket real-time updates
- Add authentication (JWT login/register)
