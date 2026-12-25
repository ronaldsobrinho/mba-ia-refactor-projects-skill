module.exports = function createEnrollmentModel(db) {
    return {
        async create(userId, courseId, tx = db) {
            const result = await tx.run(
                'INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)',
                [userId, courseId]
            );
            return { id: result.lastID, userId, courseId };
        },

        findIdsByUserId(userId, tx = db) {
            return tx.all('SELECT id FROM enrollments WHERE user_id = ?', [userId]);
        },

        deleteByUserId(userId, tx = db) {
            return tx.run('DELETE FROM enrollments WHERE user_id = ?', [userId]);
        },
    };
};
