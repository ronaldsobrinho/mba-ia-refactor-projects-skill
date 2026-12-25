module.exports = function createPaymentModel(db) {
    return {
        async create(enrollmentId, amount, status, tx = db) {
            const result = await tx.run(
                'INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)',
                [enrollmentId, amount, status]
            );
            return { id: result.lastID, enrollmentId, amount, status };
        },

        deleteByEnrollmentIds(enrollmentIds, tx = db) {
            if (enrollmentIds.length === 0) return Promise.resolve();
            const placeholders = enrollmentIds.map(() => '?').join(', ');
            return tx.run(`DELETE FROM payments WHERE enrollment_id IN (${placeholders})`, enrollmentIds);
        },
    };
};
