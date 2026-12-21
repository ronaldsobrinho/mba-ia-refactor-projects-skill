const express = require('express');
const { asyncHandler } = require('../utils/asyncHandler');

function createReportRoutes({ reportController }) {
    const router = express.Router();
    router.get('/api/admin/financial-report', asyncHandler(reportController));
    return router;
}

module.exports = { createReportRoutes };
