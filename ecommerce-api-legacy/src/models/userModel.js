module.exports = function createUserModel(db) {
    return {
        findByEmail(email) {
            return db.get('SELECT * FROM users WHERE email = ?', [email]);
        },

        findById(id) {
            return db.get('SELECT * FROM users WHERE id = ?', [id]);
        },

        async create({ name, email, passwordHash, role }, tx = db) {
            const result = await tx.run(
                'INSERT INTO users (name, email, pass, role) VALUES (?, ?, ?, ?)',
                [name, email, passwordHash, role]
            );
            return { id: result.lastID, name, email, role };
        },

        delete(id, tx = db) {
            return tx.run('DELETE FROM users WHERE id = ?', [id]);
        },
    };
};
