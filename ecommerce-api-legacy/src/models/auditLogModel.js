module.exports = function createAuditLogModel(db) {
    return {
        create(action, tx = db) {
            return tx.run("INSERT INTO audit_logs (action, created_at) VALUES (?, datetime('now'))", [action]);
        },
    };
};
