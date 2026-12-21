const express = require('express');
const { asyncHandler } = require('../utils/asyncHandler');

function createUserRoutes({ userController }) {
    const router = express.Router();
    router.delete('/api/users/:id', asyncHandler(userController));
    return router;
}

module.exports = { createUserRoutes };
