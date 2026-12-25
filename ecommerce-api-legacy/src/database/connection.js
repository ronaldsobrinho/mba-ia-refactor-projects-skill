const sqlite3 = require('sqlite3').verbose();

function createExecutor(raw) {
    const run = (sql, params = []) => new Promise((resolve, reject) => {
        raw.run(sql, params, function onRun(err) {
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

function createDatabase() {
    const executor = createExecutor(new sqlite3.Database(':memory:'));

    // Conexão única: tudo passa pela fila para que nada caia dentro de uma transação alheia.
    let queue = Promise.resolve();
    const enqueue = (work) => {
        const result = queue.then(work);
        queue = result.catch(() => {});
        return result;
    };

    return {
        run: (sql, params) => enqueue(() => executor.run(sql, params)),
        get: (sql, params) => enqueue(() => executor.get(sql, params)),
        all: (sql, params) => enqueue(() => executor.all(sql, params)),
        // `work` deve usar só o `tx` recebido; chamar o `db` ali dentro trava a fila.
        transaction: (work) => enqueue(async () => {
            await executor.run('BEGIN');
            try {
                const result = await work(executor);
                await executor.run('COMMIT');
                return result;
            } catch (err) {
                await executor.run('ROLLBACK');
                throw err;
            }
        }),
    };
}

module.exports = { createDatabase };
