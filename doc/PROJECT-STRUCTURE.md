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
