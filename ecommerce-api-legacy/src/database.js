const sqlite3 = require('sqlite3').verbose();
const { hashPassword } = require('./utils/password');

function createDatabase() {
    const raw = new sqlite3.Database(':memory:');

    const run = (sql, params = []) => new Promise((resolve, reject) => {
        raw.run(sql, params, function callback(err) {
            if (err) return reject(err);
            resolve({ lastID: this.lastID, changes: this.changes });
        });
    });

    const get = (sql, params = []) => new Promise((resolve, reject) => {
        raw.get(sql, params, (err, row) => (err ? reject(err) : resolve(row)));
    });

    const all = (sql, params = []) => new Promise((resolve, reject) => {
        raw.all(sql, params, (err, rows) => (err ? reject(err) : resolve(rows)));
    });

    return { run, get, all };
}

async function initSchema(db) {
    await db.run('CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, email TEXT, pass TEXT)');
    await db.run('CREATE TABLE courses (id INTEGER PRIMARY KEY, title TEXT, price REAL, active INTEGER)');
    await db.run('CREATE TABLE enrollments (id INTEGER PRIMARY KEY, user_id INTEGER, course_id INTEGER)');
    await db.run('CREATE TABLE payments (id INTEGER PRIMARY KEY, enrollment_id INTEGER, amount REAL, status TEXT)');
    await db.run('CREATE TABLE audit_logs (id INTEGER PRIMARY KEY, action TEXT, created_at DATETIME)');
}

async function seed(db) {
    const seedPasswordHash = hashPassword('123');
    const user = await db.run(
        'INSERT INTO users (name, email, pass) VALUES (?, ?, ?)',
        ['Leonan', 'leonan@fullcycle.com.br', seedPasswordHash],
    );
    await db.run("INSERT INTO courses (title, price, active) VALUES ('Clean Architecture', 997.00, 1), ('Docker', 497.00, 1)");
    const enrollment = await db.run('INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)', [user.lastID, 1]);
    await db.run('INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)', [enrollment.lastID, 997.00, 'PAID']);
}

async function createAndSeedDatabase() {
    const db = createDatabase();
    await initSchema(db);
    await seed(db);
    return db;
}

async function inTransaction(db, work) {
    await db.run('BEGIN');
    try {
        const result = await work();
        await db.run('COMMIT');
        return result;
    } catch (err) {
        await db.run('ROLLBACK');
        throw err;
    }
}

module.exports = { createAndSeedDatabase, inTransaction };
