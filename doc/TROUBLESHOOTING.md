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