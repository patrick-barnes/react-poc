const express = require('express');
const cors = require('cors');
const { sequelize } = require('./models');
const todosRouter = require('./routes/todos');

const app = express();
app.use(cors());
app.use(express.json());

app.use('/api/todos', todosRouter);
app.get('/', (req, res) => res.send('Express + Sequelize API is running'));

const PORT = process.env.PORT || 4000;

(async () => {
  try {
    await sequelize.authenticate();
    console.log('✅ Database authenticated');
    await sequelize.sync();
    console.log('✅ Sequelize sync complete (table auto-create)');

    app.listen(PORT, () => {
      console.log(`🚀 Server ready at http://localhost:${PORT}`);
    });
  } catch (err) {
    console.error('🔥 Startup error', err);
    process.exit(1);
  }
})();
