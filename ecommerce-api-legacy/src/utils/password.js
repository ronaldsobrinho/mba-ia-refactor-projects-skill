const crypto = require('crypto');
const { PASSWORD_HASH_KEY_LENGTH } = require('./constants');

function hashPassword(password) {
    const salt = crypto.randomBytes(16).toString('hex');
    const derived = crypto.scryptSync(password, salt, PASSWORD_HASH_KEY_LENGTH).toString('hex');
    return `${salt}:${derived}`;
}

module.exports = { hashPassword };
