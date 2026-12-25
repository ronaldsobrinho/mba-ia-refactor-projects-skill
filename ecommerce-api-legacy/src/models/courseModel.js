module.exports = function createCourseModel(db) {
    return {
        findActiveById(id) {
            return db.get('SELECT * FROM courses WHERE id = ? AND active = 1', [id]);
        },

        async create({ title, price, active = 1 }, tx = db) {
            const result = await tx.run(
                'INSERT INTO courses (title, price, active) VALUES (?, ?, ?)',
                [title, price, active]
            );
            return { id: result.lastID, title, price, active };
        },
    };
};
