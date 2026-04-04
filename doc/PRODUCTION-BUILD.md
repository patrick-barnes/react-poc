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
