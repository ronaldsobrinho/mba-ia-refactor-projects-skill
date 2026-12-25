const crypto = require('crypto');

module.exports = Object.freeze({
    port: Number(process.env.PORT) || 3000,
    dbUser: process.env.DB_USER || '',
    dbPass: process.env.DB_PASS || '',
    paymentGatewayKey: process.env.PAYMENT_GATEWAY_KEY || '',
    smtpUser: process.env.SMTP_USER || '',
    secretKey: process.env.SECRET_KEY || crypto.randomBytes(32).toString('hex'),
    tokenTtlMs: Number(process.env.TOKEN_TTL_MS) || 60 * 60 * 1000,
    adminSeedPassword: process.env.ADMIN_SEED_PASSWORD,
    userSeedPassword: process.env.USER_SEED_PASSWORD,
});
