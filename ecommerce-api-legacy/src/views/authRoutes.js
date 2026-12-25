const express = require('express');
const asyncHandler = require('../middlewares/asyncHandler');

module.exports = function createAuthRoutes({ authController }) {
    const router = express.Router();
    router.post('/api/login', asyncHandler(authController.login));
    return router;
};
