const express = require('express');
const asyncHandler = require('../middlewares/asyncHandler');

module.exports = function createAdminRoutes({ reportController, userController, requireAdmin }) {
    const router = express.Router();
    router.get('/api/admin/financial-report', requireAdmin, asyncHandler(reportController.financialReport));
    router.delete('/api/users/:id', requireAdmin, asyncHandler(userController.deleteUser));
    return router;
};
