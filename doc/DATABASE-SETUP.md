## Database Setup


### Folder

All database setup commands are run from the `server` folder.


### Running Migrations with Sequelize CLI

Before first run, apply Sequelize migrations:

`npm run db:migrate`


### Undo Migrations

`npm run db:migrate:undo` to roll back just the last migration

`npm run db:migrate:undo:all` to roll back all migrations


### Auto-Create Fallback (Development)

The app includes a fallback: `server/index.js` calls `sequelize.sync()` on startup, which auto-creates tables if migrations haven't been run.

This is for development convenience only. Use migrations in production.
