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
npm run test       # Run Jest tests
npm run test:watch # Run tests in watch mode
npm run test:coverage # Run tests with coverage report
```
