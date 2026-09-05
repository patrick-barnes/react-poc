## Project Structure

```
react-poc/
├── package.json                    # scripts
├── README.md                       # This file
|
├── server/                         # BACKEND (Nodejs, Express, Sequelize)
│   ├── .sequelizerc                  # Sequelize CLI config paths
│   ├── index.js                      # Express app entry
│   ├── package.json                  # scripts
│   ├── config/
│   │   ├── database.js                 # Sequelize config
│   │   └── config.json                 # Sequelize CLI config
│   ├── models/
│   │   ├── Todo.js                     # Todo Sequelize model
│   │   └── index.js                    # Model exports
│   ├── routes/
│   │   └── todos.js                    # CRUD routes
│   └── migrations/
│       └── 2026*-create-todos.js       # DDL
|
└── client/                         # FRONTEND (React)
    ├── index.html                    # HTML template
    ├── vite.config.js                # Vite config (API proxy)
    ├── package.json                  # scripts
    └── src/                          # SOURCE
        ├── App.jsx                     # Main App component
        ├── main.jsx                    # React entry
        └── index.css                   # Styles
 
```
