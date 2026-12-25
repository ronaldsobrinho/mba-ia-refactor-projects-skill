const crypto = require('crypto');

const SECRET_KEY_BYTES = 32;
const ONE_HOUR_MS = 60 * 60 * 1000;

module.exports = Object.freeze({
    port: Number(process.env.PORT) || 3000,
    secretKey: process.env.SECRET_KEY || crypto.randomBytes(SECRET_KEY_BYTES).toString('hex'),
    tokenTtlMs: Number(process.env.TOKEN_TTL_MS) || ONE_HOUR_MS,
    adminSeedPassword: process.env.ADMIN_SEED_PASSWORD,
    userSeedPassword: process.env.USER_SEED_PASSWORD,
});
